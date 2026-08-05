import { useState } from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import LoginForm from "../components/auth/LoginForm";
import RegisterForm from "../components/auth/RegisterForm";

// DEVELOPER: replace with your real email and GitHub link
const DEV_EMAIL = "you@example.com";
const DEV_GITHUB = "https://github.com/your-username";

const LandingPage = () => {
  const { user } = useAuth();
  const [mode, setMode] = useState("login");

  if (user) return <Navigate to="/editor" replace />;

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      <div style={{ flex: 1, display: "flex", flexDirection: "column", justifyContent: "center", padding: "3rem" }}>
        <h1 style={{ fontSize: "2.5rem", marginBottom: "0.75rem" }}>code-runner</h1>
        <p style={{ color: "var(--text-muted)", maxWidth: 420 }}>Write, run, and track code online in the browser.</p>
        <div style={{ marginTop: "2rem", display: "flex", flexDirection: "column", gap: "0.4rem" }}>
          <a href={`mailto:${DEV_EMAIL}`} style={{ color: "var(--accent)" }}>
            {DEV_EMAIL}
          </a>
          <a href={DEV_GITHUB} style={{ color: "var(--accent)" }} target="_blank" rel="noreferrer">
            GitHub
          </a>
        </div>
      </div>

      <div style={{ width: 380, padding: "3rem 2.5rem", background: "var(--surface)", borderLeft: "1px solid var(--border)" }}>
        <div className="card" style={{ padding: "1.5rem" }}>
          {mode === "login" ? <LoginForm /> : <RegisterForm />}
          <button
            className="btn btn-ghost"
            style={{ width: "100%", marginTop: "1rem" }}
            onClick={() => setMode(mode === "login" ? "register" : "login")}
          >
            {mode === "login" ? "Need an account? Register" : "Have an account? Log in"}
          </button>
        </div>
      </div>
    </div>
  );
};

export default LandingPage;
