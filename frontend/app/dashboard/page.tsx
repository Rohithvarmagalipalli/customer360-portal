"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

type CurrentUser = {
  company_name: string;
  display_name: string | null;
  first_name: string;
  last_name: string;
  email: string;
  phone: string | null;
  role: string;
  status: string;
};

export default function DashboardPage() {
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = localStorage.getItem("customer360_access_token");
    if (!token) {
      setError("Please login first.");
      return;
    }

    fetch(`${API_BASE_URL}/auth/me`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then(async (response) => {
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail ?? "Session expired.");
        setUser(data);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Could not load dashboard."));
  }, []);

  function logout() {
    localStorage.removeItem("customer360_access_token");
    window.location.href = "/login";
  }

  return (
    <section className="card">
      <h1>My Care Dashboard</h1>
      {error && <p className="error">{error} <Link href="/login">Go to login</Link></p>}
      {!user && !error && <p>Loading your portal...</p>}
      {user && (
        <>
          <p className="message">Welcome, {user.display_name ?? `${user.first_name} ${user.last_name}`}.</p>
          <div className="grid">
            <div className="tile"><strong>Care profile</strong>{user.company_name}</div>
            <div className="tile"><strong>Email</strong>{user.email}</div>
            <div className="tile"><strong>Role</strong>{user.role}</div>
            <div className="tile"><strong>Status</strong>{user.status}</div>
          </div>
          <div className="actions">
            <Link className="button" href="/appointments">Find doctors & my appointments</Link>
            <button className="button secondary dark-secondary" onClick={logout}>Logout</button>
          </div>
        </>
      )}
    </section>
  );
}
