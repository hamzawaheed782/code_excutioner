const ResultPanel = ({ result }) => {
  if (!result) {
    return (
      <div className="card fade-in" style={{ padding: "1.5rem", color: "var(--text-muted)" }}>
        Run your code to see the output here.
      </div>
    );
  }

  const isAccepted = result.status === "Accepted";

  return (
    <div className="card fade-in" style={{ padding: "1.25rem", display: "flex", flexDirection: "column", gap: "0.75rem" }}>
      <div style={{ display: "flex", gap: "0.5rem", alignItems: "center" }}>
        <span className={`badge ${isAccepted ? "badge-success" : "badge-error"}`}>{result.status}</span>
        <span style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>
          {result.time_taken}s · {result.memory_used} KB
        </span>
      </div>
      <pre className="mono" style={{ margin: 0, whiteSpace: "pre-wrap", wordBreak: "break-word" }}>
        {result.output || "(no output)"}
      </pre>
    </div>
  );
};

export default ResultPanel;
