import Editor from "@monaco-editor/react";

// keys must match backend/services/judge0.service.js LANGUAGE_IDS
export const LANGUAGES = [
  { value: "c", label: "C", monaco: "c" },
  { value: "cpp", label: "C++", monaco: "cpp" },
  { value: "java", label: "Java", monaco: "java" },
  { value: "python", label: "Python", monaco: "python" },
  { value: "csharp", label: "C#", monaco: "csharp" },
  { value: "go", label: "Go", monaco: "go" },
  { value: "rust", label: "Rust", monaco: "rust" },
  { value: "swift", label: "Swift", monaco: "swift" },
  { value: "javascript", label: "JavaScript", monaco: "javascript" },
  { value: "php", label: "PHP", monaco: "php" },
  { value: "kotlin", label: "Kotlin", monaco: "kotlin" },
  { value: "ruby", label: "Ruby", monaco: "ruby" },
  { value: "scala", label: "Scala", monaco: "scala" },
];

const CodeEditor = ({ language, onLanguageChange, code, onCodeChange, stdin, onStdinChange, onRun, running }) => {
  const monacoLang = LANGUAGES.find((l) => l.value === language)?.monaco || "plaintext";

  return (
    <div className="card fade-in" style={{ display: "flex", flexDirection: "column", height: "100%", overflow: "hidden" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "0.75rem 1rem", borderBottom: "1px solid var(--border)" }}>
        <select className="input" style={{ width: "auto" }} value={language} onChange={(e) => onLanguageChange(e.target.value)}>
          {LANGUAGES.map((l) => (
            <option key={l.value} value={l.value}>
              {l.label}
            </option>
          ))}
        </select>
        <button className="btn btn-primary" onClick={onRun} disabled={running}>
          {running ? "Running…" : "Run"}
        </button>
      </div>

      <div style={{ flex: 1, minHeight: 300 }}>
        <Editor
          language={monacoLang}
          value={code}
          onChange={(value) => onCodeChange(value ?? "")}
          theme="vs"
          options={{ fontSize: 14, minimap: { enabled: false }, fontFamily: "JetBrains Mono" }}
        />
      </div>

      <textarea
        className="input mono"
        placeholder="stdin (optional)"
        value={stdin}
        onChange={(e) => onStdinChange(e.target.value)}
        rows={3}
        style={{ borderRadius: 0, borderLeft: "none", borderRight: "none", borderBottom: "none", resize: "vertical" }}
      />
    </div>
  );
};

export default CodeEditor;
