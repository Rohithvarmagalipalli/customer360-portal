# Care360 Stage 4: Appointment Frontend

This stage connects the professional Care360 frontend to the verified Stage 3 API.

## What it adds

- **Find doctors** navigation link
- Doctor search by specialty and city
- Doctor cards with specialty, clinic, location, and rating
- Future open appointment slots for the selected doctor
- Visit type and reason category selection
- Authenticated appointment booking
- Confirmation-email success message
- **My appointments** list for the signed-in patient only
- Appointment cancellation with confirmation
- Dashboard link to appointments
- Login now opens the appointments page after OTP verification
- Demo login email defaults to `demo.user@example.com`

## Patient isolation

The browser sends only the bearer session token. It never sends a patient ID. FastAPI derives the patient from the authenticated server-side session and returns or changes only that patient's appointments.

## Local test

1. Start PostgreSQL and Mailpit with Docker Compose.
2. Start the FastAPI backend on port 8000.
3. Start the Next.js frontend on port 3000.
4. Open `http://localhost:3000/login`.
5. Sign in with the demo patient email, password, and Mailpit OTP.
6. Confirm the appointments page opens.
7. Confirm four doctors appear.
8. Select a doctor and an open future slot.
9. Confirm the appointment.
10. Confirm the success message and My appointments entry appear.
11. Confirm the confirmation email arrives in Mailpit.
12. Optionally cancel the test appointment and confirm the slot becomes available again.
