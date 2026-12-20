import { useState } from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import LoginForm from "../components/auth/LoginForm";
import RegisterForm from "../components/auth/RegisterForm";

// DEVELOPER: replace with your real email and GitHub link
const DEV_EMAIL = "hamzasid2324@gmail.com";
const DEV_GITHUB = "https://github.com/hamzawaheed782";

const LandingPage = () => {
  const { user } = useAuth();
  const [mode, setMode] = useState("login");

  if (user) return <Navigate to="/editor" replace />;

  return (
    <div className="landing-layout">
      {/* ── Hero / branding side ── */}
      <div className="landing-hero">
        <h1>code-runner</h1>
        <p style={{ color: "var(--text-muted)", maxWidth: 420, marginTop: "0.75rem" }}>
          Write, run, and track code online in the browser.
        </p>
        <div style={{ marginTop: "2rem", display: "flex", flexDirection: "column", gap: "0.4rem" }}>
          <a href={`mailto:${DEV_EMAIL}`} style={{ color: "var(--accent)" }}>
            {DEV_EMAIL}
          </a>
          <a href={DEV_GITHUB} style={{ color: "var(--accent)" }} target="_blank" rel="noreferrer">
            GitHub
          </a>
        </div>
      </div>

      {/* ── Auth panel ── */}
      <div className="landing-auth">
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

      {/* Judge0 acknowledgement — fixed bottom-left corner */}
      <a
        href="https://judge0.com"
        target="_blank"
        rel="noreferrer"
        style={{
          position: "fixed",
          bottom: "1rem",
          left: "1rem",
          display: "flex",
          alignItems: "center",
          gap: "0.4rem",
          padding: "0.35rem 0.75rem",
          borderRadius: "999px",
          background: "color-mix(in srgb, var(--lavender) 40%, white)",
          border: "1px solid var(--border)",
          fontSize: "0.72rem",
          color: "var(--text-muted)",
          textDecoration: "none",
          boxShadow: "var(--shadow)",
          transition: "opacity var(--ease)",
          opacity: 0.92,
          zIndex: 100,
        }}
        onMouseEnter={(e) => (e.currentTarget.style.opacity = "1")}
        onMouseLeave={(e) => (e.currentTarget.style.opacity = "0.92")}
      >
        Powered by <strong style={{ marginLeft: "0.2rem" }}>Judge0</strong>
      </a>
    </div>
  );
};

export default LandingPage;
