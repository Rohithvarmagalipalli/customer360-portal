# Care360 Stage 2 — Healthcare Database

Copy `database/003_create_care360_tables.sql` into `C:\Projects\customer360-portal\database`.

Run it once in DBeaver connected to PostgreSQL@localhost / customer360.

Creates patients, providers, provider_availability, appointments, insurance_policies, bills, claims, care_readiness_checks, notifications, and care_journey_events. Seeds four demo doctors.

Patient isolation: every patient-owned table has patient_id. Backend must derive patient_id from authenticated session and filter every query by it.
