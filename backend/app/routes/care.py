from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_patient
from app.email_service import send_appointment_confirmation_email
from app.schemas import (
    AppointmentBookRequest,
    AppointmentResponse,
    AvailabilityResponse,
    ProviderResponse,
)

router = APIRouter(prefix="/care", tags=["care360"])


@router.get("/providers", response_model=list[ProviderResponse])
def list_providers(
    specialty: str | None = Query(default=None),
    city: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[ProviderResponse]:
    rows = db.execute(
        text(
            """
            SELECT provider_id, full_name, specialty, clinic_name, city, state,
                   rating, accepting_new_patients
            FROM providers
            WHERE accepting_new_patients = true
              AND (CAST(:specialty AS TEXT) IS NULL OR specialty ILIKE '%' || CAST(:specialty AS TEXT) || '%')
              AND (CAST(:city AS TEXT) IS NULL OR city ILIKE '%' || CAST(:city AS TEXT) || '%')
            ORDER BY specialty, full_name
            """
        ),
        {"specialty": specialty, "city": city},
    ).mappings().all()
    return [ProviderResponse(**dict(row)) for row in rows]


@router.get("/providers/{provider_id}/availability", response_model=list[AvailabilityResponse])
def list_availability(provider_id: UUID, db: Session = Depends(get_db)) -> list[AvailabilityResponse]:
    provider = db.execute(
        text("SELECT provider_id FROM providers WHERE provider_id = :provider_id"),
        {"provider_id": provider_id},
    ).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found.")

    rows = db.execute(
        text(
            """
            SELECT availability_id, provider_id, starts_at, ends_at, status
            FROM provider_availability
            WHERE provider_id = :provider_id
              AND status = 'OPEN'
              AND starts_at > now()
            ORDER BY starts_at
            LIMIT 50
            """
        ),
        {"provider_id": provider_id},
    ).mappings().all()
    return [AvailabilityResponse(**dict(row)) for row in rows]


def _appointment_response(db: Session, appointment_id: UUID, patient_id: UUID) -> AppointmentResponse:
    row = db.execute(
        text(
            """
            SELECT a.appointment_id, a.provider_id, p.full_name AS provider_name,
                   p.specialty, p.clinic_name, p.city, p.state,
                   a.starts_at, a.ends_at, a.visit_type, a.reason_category,
                   a.status, a.confirmation_email_sent_at
            FROM appointments a
            JOIN providers p ON p.provider_id = a.provider_id
            WHERE a.appointment_id = :appointment_id
              AND a.patient_id = :patient_id
            LIMIT 1
            """
        ),
        {"appointment_id": appointment_id, "patient_id": patient_id},
    ).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Appointment not found.")
    return AppointmentResponse(**dict(row))


@router.post("/appointments", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def book_appointment(
    payload: AppointmentBookRequest,
    patient: dict = Depends(get_current_patient),
    db: Session = Depends(get_db),
) -> AppointmentResponse:
    # Lock the slot so two patients cannot book it at the same time.
    slot = db.execute(
        text(
            """
            SELECT pa.availability_id, pa.provider_id, pa.starts_at, pa.ends_at,
                   pa.status, p.full_name, p.specialty, p.clinic_name, p.city, p.state
            FROM provider_availability pa
            JOIN providers p ON p.provider_id = pa.provider_id
            WHERE pa.availability_id = :availability_id
            FOR UPDATE OF pa
            """
        ),
        {"availability_id": payload.availability_id},
    ).mappings().first()

    if not slot or slot["status"] != "OPEN" or slot["starts_at"] <= datetime.now(slot["starts_at"].tzinfo):
        db.rollback()
        raise HTTPException(status_code=409, detail="That appointment slot is no longer available.")

    appointment_id = db.execute(
        text(
            """
            INSERT INTO appointments (
                patient_id, provider_id, availability_id, starts_at, ends_at,
                visit_type, reason_category, status
            ) VALUES (
                :patient_id, :provider_id, :availability_id, :starts_at, :ends_at,
                :visit_type, :reason_category, 'CONFIRMED'
            )
            RETURNING appointment_id
            """
        ),
        {
            "patient_id": patient["patient_id"],
            "provider_id": slot["provider_id"],
            "availability_id": slot["availability_id"],
            "starts_at": slot["starts_at"],
            "ends_at": slot["ends_at"],
            "visit_type": payload.visit_type,
            "reason_category": payload.reason_category,
        },
    ).scalar_one()

    db.execute(
        text("UPDATE provider_availability SET status = 'BOOKED' WHERE availability_id = :id"),
        {"id": slot["availability_id"]},
    )

    readiness = [
        ("APPOINTMENT_CONFIRMED", "Appointment confirmed", "COMPLETE", 25),
        ("INSURANCE_VERIFIED", "Insurance verified", "PENDING", 25),
        ("INTAKE_FORM", "Intake form completed", "PENDING", 20),
        ("COPAY_REVIEWED", "Copay estimate reviewed", "PENDING", 15),
        ("REMINDER_SET", "Reminder preference set", "COMPLETE", 15),
    ]
    for key, label, check_status, weight in readiness:
        db.execute(
            text(
                """
                INSERT INTO care_readiness_checks
                    (patient_id, appointment_id, check_key, label, status, weight)
                VALUES (:patient_id, :appointment_id, :key, :label, :status, :weight)
                """
            ),
            {
                "patient_id": patient["patient_id"],
                "appointment_id": appointment_id,
                "key": key,
                "label": label,
                "status": check_status,
                "weight": weight,
            },
        )

    notification_id = db.execute(
        text(
            """
            INSERT INTO notifications
                (patient_id, channel, notification_type, recipient_masked, subject, status)
            VALUES
                (:patient_id, 'EMAIL', 'APPOINTMENT_CONFIRMATION', :recipient,
                 'Your Care360 appointment is confirmed', 'QUEUED')
            RETURNING notification_id
            """
        ),
        {"patient_id": patient["patient_id"], "recipient": patient["email"]},
    ).scalar_one()

    db.execute(
        text(
            """
            INSERT INTO care_journey_events
                (patient_id, event_type, title, description, related_entity_type, related_entity_id)
            VALUES
                (:patient_id, 'APPOINTMENT_BOOKED', 'Appointment booked',
                 :description, 'appointment', :appointment_id)
            """
        ),
        {
            "patient_id": patient["patient_id"],
            "description": f"{slot['specialty']} appointment with {slot['full_name']}",
            "appointment_id": appointment_id,
        },
    )
    db.commit()

    # Appointment stays confirmed even if local email is temporarily down.
    try:
        send_appointment_confirmation_email(
            to_email=patient["email"],
            first_name=patient["first_name"],
            provider_name=slot["full_name"],
            specialty=slot["specialty"],
            clinic_name=slot["clinic_name"],
            city=slot["city"],
            state=slot["state"],
            starts_at=slot["starts_at"],
        )
        db.execute(
            text(
                """
                UPDATE appointments
                SET confirmation_email_sent_at = now(), updated_at = now()
                WHERE appointment_id = :id AND patient_id = :patient_id
                """
            ),
            {"id": appointment_id, "patient_id": patient["patient_id"]},
        )
        db.execute(
            text("UPDATE notifications SET status='SENT', sent_at=now() WHERE notification_id=:id"),
            {"id": notification_id},
        )
        db.commit()
    except Exception:
        db.rollback()
        db.execute(
            text("UPDATE notifications SET status='FAILED' WHERE notification_id=:id"),
            {"id": notification_id},
        )
        db.commit()

    return _appointment_response(db, appointment_id, patient["patient_id"])


@router.get("/appointments/my", response_model=list[AppointmentResponse])
def my_appointments(
    patient: dict = Depends(get_current_patient),
    db: Session = Depends(get_db),
) -> list[AppointmentResponse]:
    rows = db.execute(
        text(
            """
            SELECT a.appointment_id, a.provider_id, p.full_name AS provider_name,
                   p.specialty, p.clinic_name, p.city, p.state,
                   a.starts_at, a.ends_at, a.visit_type, a.reason_category,
                   a.status, a.confirmation_email_sent_at
            FROM appointments a
            JOIN providers p ON p.provider_id = a.provider_id
            WHERE a.patient_id = :patient_id
            ORDER BY a.starts_at
            """
        ),
        {"patient_id": patient["patient_id"]},
    ).mappings().all()
    return [AppointmentResponse(**dict(row)) for row in rows]


@router.patch("/appointments/{appointment_id}/cancel", response_model=AppointmentResponse)
def cancel_appointment(
    appointment_id: UUID,
    patient: dict = Depends(get_current_patient),
    db: Session = Depends(get_db),
) -> AppointmentResponse:
    appointment = db.execute(
        text(
            """
            SELECT appointment_id, availability_id, status
            FROM appointments
            WHERE appointment_id = :appointment_id
              AND patient_id = :patient_id
            FOR UPDATE
            """
        ),
        {"appointment_id": appointment_id, "patient_id": patient["patient_id"]},
    ).mappings().first()

    # Same response whether it does not exist or belongs to another patient.
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found.")
    if appointment["status"] == "CANCELLED":
        return _appointment_response(db, appointment_id, patient["patient_id"])

    db.execute(
        text(
            """
            UPDATE appointments SET status='CANCELLED', updated_at=now()
            WHERE appointment_id=:id AND patient_id=:patient_id
            """
        ),
        {"id": appointment_id, "patient_id": patient["patient_id"]},
    )
    if appointment["availability_id"]:
        db.execute(
            text("UPDATE provider_availability SET status='OPEN' WHERE availability_id=:id"),
            {"id": appointment["availability_id"]},
        )
    db.execute(
        text(
            """
            INSERT INTO care_journey_events
                (patient_id, event_type, title, related_entity_type, related_entity_id)
            VALUES (:patient_id, 'APPOINTMENT_CANCELLED', 'Appointment cancelled',
                    'appointment', :appointment_id)
            """
        ),
        {"patient_id": patient["patient_id"], "appointment_id": appointment_id},
    )
    db.commit()
    return _appointment_response(db, appointment_id, patient["patient_id"])
