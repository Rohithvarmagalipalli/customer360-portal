# Care360 Stage 3 — Providers and Appointments API

Copy the contents of `backend/app` into `C:\Projects\customer360-portal\backend\app` and replace files. Do not delete `.venv`, `node_modules`, `backend`, or `frontend`.

Copy `database/004_seed_provider_availability.sql` into `C:\Projects\customer360-portal\database`, then run it once in a connected DBeaver editor.

New endpoints:
- GET /care/providers
- GET /care/providers/{provider_id}/availability
- POST /care/appointments (login token required)
- GET /care/appointments/my (login token required)
- PATCH /care/appointments/{appointment_id}/cancel (login token required)

Patient isolation: patient_id is derived from the server-side session. The frontend never supplies patient_id. Booking locks the slot, creates Care Readiness checks, a Care Journey event, a notification record, and sends a confirmation email through Mailpit locally.
