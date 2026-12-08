import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import CodeEditor, { HELLO_WORLD, LANGUAGES } from "../components/editor/CodeEditor";
import ResultPanel from "../components/editor/ResultPanel";
import { runCode } from "../api/submission.api";
import { useAuth } from "../context/AuthContext";

const DEFAULT_LANGUAGE = "python";

const EditorPage = () => {
  const { user, logout } = useAuth();
  const [language, setLanguage] = useState(DEFAULT_LANGUAGE);
  // Start with the Python Hello World snippet and tutorial mode active
  const [code, setCode] = useState(HELLO_WORLD[DEFAULT_LANGUAGE]);
  const [isTutorial, setIsTutorial] = useState(true);
  const [stdin, setStdin] = useState("");
  const [result, setResult] = useState(null);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    console.info("[EDITOR]", "Editor page reached", { user: user?.name });
  }, [user]);

  // Mobile stdin drawer
  const [stdinOpen, setStdinOpen] = useState(false);

  // When the user picks a different language, show that language's Hello World snippet
  const handleLanguageChange = (lang) => {
    setLanguage(lang);
    setCode(HELLO_WORLD[lang] ?? "");
    setIsTutorial(true);
  };

  // Called when the user presses any key except Tab — clears the snippet
  const dismissTutorial = () => {
    setIsTutorial(false);
    setCode("");
  };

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
    <div className="page-shell">
      {/* ── Header ── */}
      <header className="app-header">
        <h2>code-runner</h2>
        <div className="app-header-nav">
          <span className="header-username" style={{ color: "var(--text-muted)" }}>
            {user?.name}
          </span>
          <Link to="/history" className="btn btn-ghost">
            History
          </Link>
          <button className="btn btn-ghost" onClick={logout}>
            Log out
          </button>
        </div>
      </header>

      {error && (
        <span style={{ color: "var(--error)", fontSize: "0.85rem", flexShrink: 0 }}>
          {error}
        </span>
      )}

      {/* ── Main workspace — always shows both panels ── */}
      <div className="editor-workspace">
        {/* Editor column */}
        <div style={{ flex: 2, minHeight: 0, display: "flex", flexDirection: "column" }}>
          <CodeEditor
            language={language}
            onLanguageChange={handleLanguageChange}
            code={code}
            onCodeChange={setCode}
            stdin={stdin}
            onStdinChange={setStdin}
            onRun={handleRun}
            running={running}
            isTutorial={isTutorial}
            onDismissTutorial={dismissTutorial}
            stdinOpen={stdinOpen}
            onStdinToggle={() => setStdinOpen((o) => !o)}
          />
        </div>

        {/* Result column */}
        <div style={{ flex: 1, minHeight: 0, overflowY: "auto" }}>
          <ResultPanel result={result} />
        </div>
      </div>

      {/* ── Mobile sticky bottom toolbar ── */}
      <div className="sticky-toolbar">
        <select
          className="input"
          style={{ flex: 1 }}
          value={language}
          onChange={(e) => handleLanguageChange(e.target.value)}
        >
          {LANGUAGES.map((l) => (
            <option key={l.value} value={l.value}>{l.label}</option>
          ))}
        </select>
        <button className="btn btn-primary" onClick={handleRun} disabled={running}>
          {running ? "Running…" : "▶ Run"}
        </button>
      </div>
    </div>
  );
};

export default EditorPage;
