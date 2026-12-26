import Link from "next/link";

const metrics = [
  ["Doctor appointments", "Book, reschedule, cancel"],
  ["Care Readiness Score", "Know before your visit"],
  ["Insurance + billing", "Clear status, no surprises"],
  ["Private by design", "Only your information"],
];

const features = [
  ["Find and book doctors", "Search by specialty and location, choose an available time, and receive an appointment confirmation email."],
  ["Care Readiness Score", "See whether insurance is verified, intake is complete, reminders are set, and copay estimate is reviewed before your visit."],
  ["Insurance management", "Update insurance information with authorization for sensitive changes and track verification status."],
  ["Billing transparency", "Understand total charge, insurance adjustment, insurance payment, and patient balance in simple language."],
  ["Care Journey Timeline", "Follow registration, insurance verification, appointment, claim, billing, and support updates in one timeline."],
  ["Agentforce care assistant", "Ask about your own appointments, bills, insurance, and readiness. The assistant cannot access another patient's information."],
];

export default function HomePage() {
  return (
    <>
      <section className="hero-shell">
        <div className="hero-copy">
          <p className="eyebrow">Healthcare portal · Salesforce · Data Engineering · AI</p>
          <h1>Your care, appointments, insurance, and bills — ready before you arrive.</h1>
          <p className="hero-subtitle">
            Care360 helps patients schedule doctor appointments, receive confirmation
            emails, manage insurance and billing, track care readiness, and ask an
            Agentforce assistant grounded only in their own cleaned, approved data.
          </p>
          <div className="actions">
            <Link className="button" href="/register">Create patient account</Link>
            <Link className="button secondary" href="/login">Sign in with OTP</Link>
          </div>
          <div className="trust-row">
            <span>✓ OTP every login</span>
            <span>✓ Appointment confirmation email</span>
            <span>✓ Only your information</span>
          </div>
        </div>

        <div className="product-preview" aria-label="Care360 patient dashboard preview">
          <div className="preview-top">
            <span className="dot" /><span className="dot" /><span className="dot" />
            <strong>Care360 Patient Console</strong>
          </div>
          <div className="preview-body">
            <div className="preview-sidebar">
              <span className="active">My Care</span>
              <span>Appointments</span>
              <span>Insurance</span>
              <span>Billing</span>
              <span>Agentforce</span>
            </div>
            <div className="preview-main">
              <p className="preview-label">Next appointment</p>
              <h2>Dr. Sarah Johnson</h2>
              <div className="score-row">
                <div><strong>82%</strong><span>Care readiness</span></div>
                <div><strong>Verified</strong><span>Insurance</span></div>
                <div><strong>$40</strong><span>Est. copay</span></div>
              </div>
              <div className="agent-card">
                <span>Agentforce</span>
                <p>“You are almost ready. Complete the intake form before Tuesday’s appointment.”</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="metrics">
        {metrics.map(([title, text]) => (
          <div key={title}><strong>{title}</strong><span>{text}</span></div>
        ))}
      </section>

      <section id="care" className="section">
        <p className="eyebrow dark">Care360 platform</p>
        <h2>Everything patients need before, during, and after care</h2>
        <p className="section-subtitle">
          Built foundation first: secure identity, patient isolation, clean data,
          Salesforce sync, email notifications, and only then AI assistance.
        </p>
        <div className="feature-grid">
          {features.map(([title, text]) => (
            <article className="feature-card" key={title}>
              <h3>{title}</h3>
              <p>{text}</p>
            </article>
          ))}
        </div>
      </section>

      <section id="readiness" className="security-band">
        <div>
          <p className="eyebrow">Private by design</p>
          <h2>Every patient sees only their own information.</h2>
          <p>
            Passwords are stored only as Argon2 hashes and shown to admins as
            <strong> ***********</strong>. OTPs expire in five minutes, sensitive
            insurance changes require authorization, and Agentforce is bound to the
            logged-in patient session.
          </p>
        </div>
        <Link className="button light" href="/register">Start securely</Link>
      </section>
    </>
  );
}
