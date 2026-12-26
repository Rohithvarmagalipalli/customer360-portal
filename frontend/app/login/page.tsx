"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("demo.patient@example.com");
  const [password, setPassword] = useState("");
  const [otpCode, setOtpCode] = useState("");
  const [otpSent, setOtpSent] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function startLogin(event: React.FormEvent) {
    event.preventDefault();
    setMessage("");
    setError("");
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE_URL}/auth/login/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "Login failed.");
      setOtpSent(true);
      setMessage("OTP sent. Check Mailpit at http://localhost:8025");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed.");
    } finally {
      setLoading(false);
    }
  }

  async function verifyOtp(event: React.FormEvent) {
    event.preventDefault();
    setMessage("");
    setError("");
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE_URL}/auth/login/verify`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, otp_code: otpCode }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "OTP verification failed.");
      localStorage.setItem("customer360_access_token", data.access_token);
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "OTP verification failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card">
      <h1>Patient sign in</h1>
      <p>Enter your email and password. We will email a one-time code for every login so only you can access your care information.</p>
      {message && <p className="message">{message}</p>}
      {error && <p className="error">{error}</p>}

      {!otpSent ? (
        <form onSubmit={startLogin}>
          <label>Email<input value={email} onChange={(e) => setEmail(e.target.value)} type="email" required /></label>
          <label>Password<input value={password} onChange={(e) => setPassword(e.target.value)} type="password" required /></label>
          <button className="button" disabled={loading}>{loading ? "Sending OTP..." : "Send OTP"}</button>
        </form>
      ) : (
        <form onSubmit={verifyOtp}>
          <label>6-digit OTP<input value={otpCode} onChange={(e) => setOtpCode(e.target.value)} inputMode="numeric" pattern="[0-9]{6}" maxLength={6} required /></label>
          <button className="button" disabled={loading}>{loading ? "Verifying..." : "Verify OTP and login"}</button>
        </form>
      )}
    </section>
  );
}
