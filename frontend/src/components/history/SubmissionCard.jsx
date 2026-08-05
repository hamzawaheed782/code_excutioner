import { LANGUAGES } from "../editor/CodeEditor";

const SubmissionCard = ({ submission, onClick }) => {
  const isAccepted = submission.status === "Accepted";
  const langLabel = LANGUAGES.find((l) => l.value === submission.language)?.label || submission.language;
  const snippet = submission.code?.slice(0, 80);

  return (
    <div
      className="card fade-in"
      onClick={onClick}
      style={{ padding: "1rem", cursor: "pointer", display: "flex", flexDirection: "column", gap: "0.4rem" }}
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
  );
};

export default SubmissionCard;
