# Care360 Portal — Healthcare Product Blueprint

## Product decision

Build a demo healthcare operations portal where patients can:

- Register and login with password + email OTP on every login
- Find doctors by specialty and location
- Schedule, reschedule, and cancel appointments
- View appointment reminders
- Manage insurance information
- View bills, claim status, copay, deductible, and payment status
- Update profile information with authorization for sensitive changes
- Raise support cases
- Ask Agentforce about their own appointments, billing, and insurance

This is a portfolio/demo system using synthetic data only. No real payments, real patient data, diagnosis, prescriptions, emergency care, or medical advice.

## Non-negotiable patient isolation

Every patient can access only their own information.

Rules:

1. The backend derives `patient_id` from the authenticated server-side session, never from a patient ID supplied by the frontend or Agentforce prompt.
2. Every patient-owned query includes the authenticated patient boundary.
3. Appointment, insurance, billing, document, case, and profile endpoints verify ownership before returning or changing data.
4. Cross-patient access returns a generic not-found/forbidden response without revealing whether another patient's record exists.
5. Agentforce actions receive the authenticated patient boundary from FastAPI and enforce it again server-side.
6. Admin/support access is role-based, audited, and never exposes passwords, OTPs, or session tokens.
7. Automated tests must prove Patient A cannot read, update, cancel, or ask about Patient B's appointments, insurance, bills, documents, or cases.
8. PostgreSQL row-level security can be added as defense in depth after application-level authorization is tested.

## Free/demo stack

- Frontend: Next.js
- Backend: FastAPI
- Database: PostgreSQL in Docker with pgvector
- Local email: Mailpit
- Salesforce: free Developer Edition org within Salesforce limits
- Virtual agent: Salesforce Agentforce through Agent API
- ETL: Python + SQL
- Modeling/data quality: dbt + tests
- Source control/CI: GitHub + GitHub Actions
- Local orchestration: Docker Compose

Production healthcare use would require paid licensing, HIPAA-appropriate infrastructure, security review, BAAs where applicable, real identity proofing, payment compliance, monitoring, backups, and legal review. This demo must not claim HIPAA certification.

## Core data model

Identity/security:

- patients
- portal_users
- otp_challenges
- sessions
- profile_change_requests
- audit_logs

Healthcare operations:

- providers
- provider_locations
- provider_availability
- appointments
- insurance_policies
- insurance_verifications
- bills
- bill_line_items
- claims
- payments_demo
- support_cases
- documents_metadata

Data engineering:

- bronze raw imports
- silver cleaned patients/providers/appointments/insurance/billing
- gold patient360, appointment utilization, billing status, insurance verification, data quality
- quarantine tables for invalid/duplicate records

Salesforce:

- Account for clinic/location or household where appropriate
- Contact for patient/provider contact records
- Case for support/billing/insurance issues
- Task for follow-ups
- Custom objects for Appointment, Insurance Policy, Bill, and Claim if needed

## Sensitive updates

Normal updates:

- Preferred name
- Notification preferences
- Preferred language

Medium-risk updates requiring fresh OTP:

- Phone
- Mailing address
- Emergency contact

High-risk updates requiring OTP + admin authorization:

- Login email
- Legal name
- Date of birth
- Insurance member ID
- Insurance plan
- Billing guarantor
- Payment method reference

Pending sensitive values must not replace verified values in the portal, Salesforce, warehouse, or Agentforce until approved.

## Agentforce boundaries

Allowed:

- Next appointment
- Appointment preparation instructions from approved clinic content
- Reschedule/cancel request initiation with confirmation
- Bill balance and due date
- Claim/insurance verification status
- Profile update status
- Support case status

Not allowed:

- Diagnosis
- Treatment recommendations
- Prescription advice
- Lab/report interpretation
- Emergency triage
- Another patient's information
- Passwords, OTPs, tokens, or full insurance/payment secrets

## Quality gates

Before calling a stage complete:

- Backend tests pass
- Frontend builds
- Patient-isolation tests pass
- OTP expiry/attempt/cooldown tests pass
- No secrets in Git
- Database migrations are repeatable
- API errors do not leak private data
- Audit logs cover sensitive actions
- Demo data is synthetic
- README explains architecture, limits, and how to run locally


## Email notifications

When a patient confirms an appointment, Care360 sends a confirmation email to the patient's registered email address.

Email events:

- Registration welcome / email verification
- OTP on every login
- Appointment confirmation
- Appointment reminder before visit
- Appointment rescheduled
- Appointment cancelled
- Insurance update approved/rejected
- Insurance verification completed or needs attention
- Bill ready / patient balance available
- Support case created/updated

Appointment confirmation email includes only the minimum necessary details: patient first name, provider name, specialty, clinic/location, date/time/timezone, appointment status, preparation checklist link, and portal login link. It must not include passwords, OTPs, full insurance member ID, diagnosis, treatment notes, or another patient's information.

Local demo uses Mailpit. Production would use a compliant transactional email provider with SPF, DKIM, DMARC, bounce handling, unsubscribe/preference controls for non-essential messages, and audit logs for sent/failed notifications.
