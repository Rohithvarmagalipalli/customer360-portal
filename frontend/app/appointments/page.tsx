"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

type Provider = {
  provider_id: string;
  full_name: string;
  specialty: string;
  clinic_name: string;
  city: string;
  state: string;
  rating: number | string | null;
  accepting_new_patients: boolean;
};

type Availability = {
  availability_id: string;
  provider_id: string;
  starts_at: string;
  ends_at: string;
  status: string;
};

type Appointment = {
  appointment_id: string;
  provider_id: string;
  provider_name: string;
  specialty: string;
  clinic_name: string;
  city: string;
  state: string;
  starts_at: string;
  ends_at: string;
  visit_type: string;
  reason_category: string;
  status: string;
  confirmation_email_sent_at: string | null;
};

function formatDateTime(value: string) {
  return new Intl.DateTimeFormat("en-US", {
    timeZone: "America/Chicago",
    weekday: "short",
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
    timeZoneName: "short",
  }).format(new Date(value));
}

async function readJson(response: Response) {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail ?? "Something went wrong. Please try again.");
  }
  return data;
}

export default function AppointmentsPage() {
  const [providers, setProviders] = useState<Provider[]>([]);
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [slots, setSlots] = useState<Availability[]>([]);
  const [selectedProvider, setSelectedProvider] = useState<Provider | null>(null);
  const [selectedSlot, setSelectedSlot] = useState<Availability | null>(null);
  const [specialty, setSpecialty] = useState("");
  const [city, setCity] = useState("");
  const [visitType, setVisitType] = useState("IN_PERSON");
  const [reasonCategory, setReasonCategory] = useState("GENERAL");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loadingProviders, setLoadingProviders] = useState(true);
  const [loadingSlots, setLoadingSlots] = useState(false);
  const [booking, setBooking] = useState(false);
  const [cancellingId, setCancellingId] = useState("");

  const token = useCallback(() => localStorage.getItem("customer360_access_token"), []);

  const loadProviders = useCallback(async () => {
    setLoadingProviders(true);
    setError("");
    try {
      const params = new URLSearchParams();
      if (specialty.trim()) params.set("specialty", specialty.trim());
      if (city.trim()) params.set("city", city.trim());
      const query = params.toString();
      const response = await fetch(`${API_BASE_URL}/care/providers${query ? `?${query}` : ""}`);
      setProviders(await readJson(response));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load doctors.");
    } finally {
      setLoadingProviders(false);
    }
  }, [specialty, city]);

  const loadAppointments = useCallback(async () => {
    const accessToken = token();
    if (!accessToken) return;
    try {
      const response = await fetch(`${API_BASE_URL}/care/appointments/my`, {
        headers: { Authorization: `Bearer ${accessToken}` },
      });
      setAppointments(await readJson(response));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load your appointments.");
    }
  }, [token]);

  useEffect(() => {
    void loadProviders();
    void loadAppointments();
    // Initial load only; search button reloads providers with filters.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const specialties = useMemo(
    () => Array.from(new Set(providers.map((provider) => provider.specialty))).sort(),
    [providers],
  );
  const cities = useMemo(
    () => Array.from(new Set(providers.map((provider) => provider.city))).sort(),
    [providers],
  );

  async function chooseProvider(provider: Provider) {
    setSelectedProvider(provider);
    setSelectedSlot(null);
    setSlots([]);
    setMessage("");
    setError("");
    setLoadingSlots(true);
    try {
      const response = await fetch(
        `${API_BASE_URL}/care/providers/${provider.provider_id}/availability`,
      );
      setSlots(await readJson(response));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load available times.");
    } finally {
      setLoadingSlots(false);
    }
  }

  async function bookAppointment() {
    const accessToken = token();
    if (!accessToken) {
      setError("Please sign in before booking an appointment.");
      return;
    }
    if (!selectedProvider || !selectedSlot) {
      setError("Choose a doctor and an available time first.");
      return;
    }

    setBooking(true);
    setMessage("");
    setError("");
    try {
      const response = await fetch(`${API_BASE_URL}/care/appointments`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          availability_id: selectedSlot.availability_id,
          visit_type: visitType,
          reason_category: reasonCategory,
        }),
      });
      const appointment: Appointment = await readJson(response);
      setMessage(
        `Appointment confirmed with ${appointment.provider_name} on ${formatDateTime(appointment.starts_at)}. A confirmation email was sent to your registered email.`,
      );
      setSelectedSlot(null);
      await Promise.all([loadAppointments(), chooseProvider(selectedProvider)]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not book this appointment.");
    } finally {
      setBooking(false);
    }
  }

  async function cancelAppointment(appointment: Appointment) {
    const accessToken = token();
    if (!accessToken) {
      setError("Please sign in before cancelling an appointment.");
      return;
    }
    const confirmed = window.confirm(
      `Cancel your appointment with ${appointment.provider_name} on ${formatDateTime(appointment.starts_at)}?`,
    );
    if (!confirmed) return;

    setCancellingId(appointment.appointment_id);
    setMessage("");
    setError("");
    try {
      const response = await fetch(
        `${API_BASE_URL}/care/appointments/${appointment.appointment_id}/cancel`,
        {
          method: "PATCH",
          headers: { Authorization: `Bearer ${accessToken}` },
        },
      );
      await readJson(response);
      setMessage("Appointment cancelled. The time slot is available again.");
      await loadAppointments();
      if (selectedProvider?.provider_id === appointment.provider_id) {
        await chooseProvider(selectedProvider);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not cancel this appointment.");
    } finally {
      setCancellingId("");
    }
  }

  return (
    <section className="appointments-shell">
      <div className="appointments-hero">
        <p className="eyebrow">Care360 appointments</p>
        <h1>Find a doctor and book your visit.</h1>
        <p>
          Search by specialty or city, choose an open time, and receive a confirmation email.
          Your appointments are visible only to your signed-in patient account.
        </p>
      </div>

      {message && <p className="message appointments-alert">{message}</p>}
      {error && (
        <p className="error appointments-alert">
          {error} <Link href="/login">Go to sign in</Link>
        </p>
      )}

      <div className="appointments-layout">
        <div className="appointments-panel">
          <div className="panel-heading">
            <div>
              <p className="preview-label">Step 1</p>
              <h2>Choose your doctor</h2>
            </div>
            <span className="count-pill">{providers.length} doctors</span>
          </div>

          <div className="filter-grid">
            <label>
              Specialty
              <input
                list="specialty-options"
                value={specialty}
                onChange={(event) => setSpecialty(event.target.value)}
                placeholder="Primary Care"
              />
              <datalist id="specialty-options">
                {specialties.map((item) => <option key={item} value={item} />)}
              </datalist>
            </label>
            <label>
              City
              <input
                list="city-options"
                value={city}
                onChange={(event) => setCity(event.target.value)}
                placeholder="Plano"
              />
              <datalist id="city-options">
                {cities.map((item) => <option key={item} value={item} />)}
              </datalist>
            </label>
            <button className="button filter-button" onClick={() => void loadProviders()}>
              Search doctors
            </button>
          </div>

          {loadingProviders ? (
            <p className="muted-text">Loading doctors...</p>
          ) : providers.length === 0 ? (
            <p className="muted-text">No doctors match those filters. Clear a filter and search again.</p>
          ) : (
            <div className="provider-grid">
              {providers.map((provider) => (
                <button
                  key={provider.provider_id}
                  className={`provider-card ${selectedProvider?.provider_id === provider.provider_id ? "selected" : ""}`}
                  onClick={() => void chooseProvider(provider)}
                >
                  <span className="provider-avatar">{provider.full_name.replace("Dr. ", "").charAt(0)}</span>
                  <span className="provider-copy">
                    <strong>{provider.full_name}</strong>
                    <span>{provider.specialty}</span>
                    <span>{provider.clinic_name}</span>
                    <span>{provider.city}, {provider.state}</span>
                  </span>
                  <span className="rating-pill">★ {provider.rating ?? "New"}</span>
                </button>
              ))}
            </div>
          )}
        </div>

        <aside className="appointments-panel booking-panel">
          <p className="preview-label">Step 2</p>
          <h2>Choose a time</h2>
          {!selectedProvider ? (
            <p className="muted-text">Select a doctor to see open appointment times.</p>
          ) : (
            <>
              <div className="selected-provider">
                <strong>{selectedProvider.full_name}</strong>
                <span>{selectedProvider.specialty} · {selectedProvider.clinic_name}</span>
                <span>{selectedProvider.city}, {selectedProvider.state}</span>
              </div>

              {loadingSlots ? (
                <p className="muted-text">Loading available times...</p>
              ) : slots.length === 0 ? (
                <p className="muted-text">No future open slots are available for this doctor.</p>
              ) : (
                <div className="slot-grid">
                  {slots.slice(0, 20).map((slot) => (
                    <button
                      key={slot.availability_id}
                      className={`slot-button ${selectedSlot?.availability_id === slot.availability_id ? "selected" : ""}`}
                      onClick={() => setSelectedSlot(slot)}
                    >
                      {formatDateTime(slot.starts_at)}
                    </button>
                  ))}
                </div>
              )}

              <div className="booking-options">
                <label>
                  Visit type
                  <select value={visitType} onChange={(event) => setVisitType(event.target.value)}>
                    <option value="IN_PERSON">In person</option>
                    <option value="TELEHEALTH">Telehealth</option>
                  </select>
                </label>
                <label>
                  Reason category
                  <select value={reasonCategory} onChange={(event) => setReasonCategory(event.target.value)}>
                    <option value="GENERAL">General visit</option>
                    <option value="FOLLOW_UP">Follow-up</option>
                    <option value="PREVENTIVE">Preventive care</option>
                    <option value="CONSULTATION">Consultation</option>
                  </select>
                </label>
              </div>

              <button
                className="button book-button"
                disabled={!selectedSlot || booking}
                onClick={() => void bookAppointment()}
              >
                {booking ? "Booking..." : selectedSlot ? "Confirm appointment" : "Select a time to book"}
              </button>
              <p className="privacy-note">
                Care360 derives your patient identity from your secure session. The browser never sends a patient ID.
              </p>
            </>
          )}
        </aside>
      </div>

      <div className="appointments-panel my-appointments">
        <div className="panel-heading">
          <div>
            <p className="preview-label">Your care</p>
            <h2>My appointments</h2>
          </div>
          <button className="button secondary dark-secondary" onClick={() => void loadAppointments()}>
            Refresh
          </button>
        </div>

        {appointments.length === 0 ? (
          <p className="muted-text">No appointments yet. Book your first visit above.</p>
        ) : (
          <div className="appointment-list">
            {appointments.map((appointment) => (
              <article key={appointment.appointment_id} className="appointment-card">
                <div>
                  <span className={`status-pill ${appointment.status.toLowerCase()}`}>{appointment.status}</span>
                  <h3>{appointment.provider_name}</h3>
                  <p>{appointment.specialty} · {appointment.clinic_name}</p>
                  <p>{appointment.city}, {appointment.state}</p>
                  <strong>{formatDateTime(appointment.starts_at)}</strong>
                  <p>
                    {appointment.visit_type.replace("_", " ")} · {appointment.reason_category.replace("_", " ")}
                  </p>
                  <p>
                    Confirmation email: {appointment.confirmation_email_sent_at ? "Sent" : "Not sent yet"}
                  </p>
                </div>
                {appointment.status === "CONFIRMED" && (
                  <button
                    className="button cancel-button"
                    disabled={cancellingId === appointment.appointment_id}
                    onClick={() => void cancelAppointment(appointment)}
                  >
                    {cancellingId === appointment.appointment_id ? "Cancelling..." : "Cancel appointment"}
                  </button>
                )}
              </article>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
