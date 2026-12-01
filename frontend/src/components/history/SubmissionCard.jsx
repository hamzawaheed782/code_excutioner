import { LANGUAGES } from "../editor/CodeEditor";

const SubmissionCard = ({ submission, onClick, selected, onSelect }) => {
  const isAccepted = submission.status === "Accepted";
  const langLabel = LANGUAGES.find((l) => l.value === submission.language)?.label || submission.language;
  const snippet = submission.code?.slice(0, 80);

  return (
    <div
      className="card fade-in"
      style={{
        padding: "1rem",
        display: "flex",
        alignItems: "flex-start",
        gap: "0.75rem",
      }}
    >
      {/* Checkbox — stopPropagation prevents it from triggering the detail-view click */}
      <input
        type="checkbox"
        checked={!!selected}
        onChange={onSelect}
        onClick={(e) => e.stopPropagation()}
        style={{
          marginTop: "0.25rem",
          accentColor: "var(--accent)",
          cursor: "pointer",
          width: "1rem",
          height: "1rem",
          flexShrink: 0,
        }}
      />

      {/* Card content — clicking here opens the detail view */}
      <div
        style={{ flex: 1, cursor: "pointer", display: "flex", flexDirection: "column", gap: "0.4rem" }}
        onClick={onClick}
      >
        <div style={{ display: "flex", justifyContent: "space-between" }}>
          <strong>{langLabel}</strong>
          <span className={`badge ${isAccepted ? "badge-success" : "badge-error"}`}>{submission.status}</span>
        </div>
        <code className="mono" style={{ fontSize: "0.8rem", color: "var(--text-muted)" }}>
          {snippet}
          {submission.code?.length > 80 ? "…" : ""}
        </code>
        <span style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>
          {new Date(submission.createdAt).toLocaleString()}
        </span>
      </div>
    </div>
  );
};

export default SubmissionCard;
