import os
import smtplib
from email.message import EmailMessage


def send_otp_email(to_email: str, otp_code: str) -> None:
    """Send an OTP email through SMTP.

    Local development uses Mailpit:
    - SMTP: localhost:1025
    - Web inbox: http://localhost:8025

    Production can point SMTP_HOST/SMTP_PORT/SMTP_USERNAME/SMTP_PASSWORD
    to a real provider later. Never log the OTP code.
    """
    smtp_host = os.getenv("SMTP_HOST", "localhost")
    smtp_port = int(os.getenv("SMTP_PORT", "1025"))
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_use_tls = os.getenv("SMTP_USE_TLS", "false").lower() == "true"
    from_email = os.getenv("SMTP_FROM_EMAIL", "no-reply@customer360.local")

    message = EmailMessage()
    message["From"] = from_email
    message["To"] = to_email
    message["Subject"] = "Your Customer360 Portal login code"
    message.set_content(
        "Your Customer360 Portal login code is: "
        f"{otp_code}\n\n"
        "This code expires in 5 minutes. "
        "If you did not try to log in, ignore this email."
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as smtp:
        if smtp_use_tls:
            smtp.starttls()
        if smtp_username and smtp_password:
            smtp.login(smtp_username, smtp_password)
        smtp.send_message(message)


def send_appointment_confirmation_email(
    *,
    to_email: str,
    first_name: str,
    provider_name: str,
    specialty: str,
    clinic_name: str,
    city: str,
    state: str,
    starts_at,
) -> None:
    """Send minimum-necessary appointment confirmation details."""
    smtp_host = os.getenv("SMTP_HOST", "localhost")
    smtp_port = int(os.getenv("SMTP_PORT", "1025"))
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_use_tls = os.getenv("SMTP_USE_TLS", "false").lower() == "true"
    from_email = os.getenv("SMTP_FROM_EMAIL", "no-reply@care360.local")

    when = starts_at.strftime("%A, %B %d, %Y at %I:%M %p %Z")
    message = EmailMessage()
    message["From"] = from_email
    message["To"] = to_email
    message["Subject"] = "Your Care360 appointment is confirmed"
    message.set_content(
        f"Hello {first_name},\n\n"
        "Your Care360 appointment is confirmed.\n\n"
        f"Provider: {provider_name} ({specialty})\n"
        f"Clinic: {clinic_name}, {city}, {state}\n"
        f"Date and time: {when}\n"
        "Status: Confirmed\n\n"
        "Login to Care360 to review your Care Readiness checklist, "
        "reschedule, or cancel.\n"
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as smtp:
        if smtp_use_tls:
            smtp.starttls()
        if smtp_username and smtp_password:
            smtp.login(smtp_username, smtp_password)
        smtp.send_message(message)
