import { useState } from "react";
import { useAuth } from "../../context/AuthContext";
import { googleLoginUrl } from "../../api/auth.api";

const LoginForm = () => {
  const { login } = useAuth();
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await login(form);
    } catch (err) {
      setError(err.response?.data?.message || "Login failed");
    }
  };

  return (
    <form onSubmit={handleSubmit} className="fade-in" style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
      <h3>Log in</h3>
      <input
        className="input"
        type="email"
        placeholder="Email"
        value={form.email}
        onChange={(e) => setForm({ ...form, email: e.target.value })}
        required
      />
      <input
        className="input"
        type="password"
        placeholder="Password"
        value={form.password}
        onChange={(e) => setForm({ ...form, password: e.target.value })}
        required
      />
      {error && <span style={{ color: "var(--error)", fontSize: "0.85rem" }}>{error}</span>}
      <button className="btn btn-primary" type="submit">
        Log in
      </button>
      <a href={googleLoginUrl} className="btn btn-ghost" style={{ textAlign: "center", textDecoration: "none" }}>
        Continue with Google
      </a>
    </form>
  );
};

export default LoginForm;
