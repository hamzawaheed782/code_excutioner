import { useState } from "react";
import { Link } from "react-router-dom";
import CodeEditor from "../components/editor/CodeEditor";
import ResultPanel from "../components/editor/ResultPanel";
import { runCode } from "../api/submission.api";
import { useAuth } from "../context/AuthContext";

const EditorPage = () => {
  const { user, logout } = useAuth();
  const [language, setLanguage] = useState("python");
  const [code, setCode] = useState("");
  const [stdin, setStdin] = useState("");
  const [result, setResult] = useState(null);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");

  const handleRun = async () => {
    setRunning(true);
    setError("");
    try {
      const res = await runCode({ language, code, stdin });
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.message || "Run failed");
    } finally {
      setRunning(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100vh", padding: "1.5rem", gap: "1rem" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2>code-runner</h2>
        <div style={{ display: "flex", gap: "0.75rem", alignItems: "center" }}>
          <span style={{ color: "var(--text-muted)" }}>{user?.name}</span>
          <Link to="/history" className="btn btn-ghost">
            History
          </Link>
          <button className="btn btn-ghost" onClick={logout}>
            Log out
          </button>
        </div>
      </header>

      {error && <span style={{ color: "var(--error)" }}>{error}</span>}

      <div style={{ display: "flex", gap: "1rem", flex: 1, minHeight: 0 }}>
        <div style={{ flex: 2, minHeight: 0 }}>
          <CodeEditor
            language={language}
            onLanguageChange={setLanguage}
            code={code}
            onCodeChange={setCode}
            stdin={stdin}
            onStdinChange={setStdin}
            onRun={handleRun}
            running={running}
          />
        </div>
        <div style={{ flex: 1, minHeight: 0, overflowY: "auto" }}>
          <ResultPanel result={result} />
        </div>
      </div>
    </div>
  );
};

export default EditorPage;
