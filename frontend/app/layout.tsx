import "./globals.css";
import Link from "next/link";

export const metadata = {
  title: "Care360 Portal",
  description: "Secure healthcare portal for appointments, insurance, billing, and Agentforce.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="topbar">
          <Link href="/" className="brand">
            <span className="brand-mark">Care</span>
            <span>Care360 Portal</span>
          </Link>
          <nav>
            <Link href="/#care">Care</Link>
            <Link href="/#readiness">Readiness</Link>
            <Link href="/appointments">Find doctors</Link>
            <Link href="/dashboard">Dashboard</Link>
            <Link href="/login" className="nav-login">Sign in</Link>
            <Link href="/register" className="nav-cta">Get started</Link>
          </nav>
        </header>
        <main>{children}</main>
        <footer className="footer">
          <span>Care360 Portal</span>
          <span>Appointments · Insurance · Billing · Salesforce · ETL · Agentforce</span>
        </footer>
      </body>
    </html>
  );
}
