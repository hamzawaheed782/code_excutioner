import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listSubmissions, getSubmission } from "../api/submission.api";
import SubmissionCard from "../components/history/SubmissionCard";
import ResultPanel from "../components/editor/ResultPanel";

const HistoryPage = () => {
  const [submissions, setSubmissions] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    listSubmissions()
      .then((res) => setSubmissions(res.data))
      .finally(() => setLoading(false));
  }, []);

  const openDetail = async (id) => {
    const res = await getSubmission(id);
    setSelected(res.data);
  };

  return (
    <div style={{ padding: "1.5rem", display: "flex", flexDirection: "column", gap: "1rem", minHeight: "100vh" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2>History</h2>
        <Link to="/editor" className="btn btn-ghost">
          Back to editor
        </Link>
      </header>

      <div style={{ display: "flex", gap: "1.5rem", flex: 1 }}>
        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: "0.75rem", overflowY: "auto" }}>
          {loading && <span style={{ color: "var(--text-muted)" }}>Loading…</span>}
          {!loading && submissions.length === 0 && <span style={{ color: "var(--text-muted)" }}>No submissions yet.</span>}
          {submissions.map((s) => (
            <SubmissionCard key={s._id} submission={s} onClick={() => openDetail(s._id)} />
          ))}
        </div>

        <div style={{ flex: 1 }}>
          {selected ? (
            <div className="fade-in" style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
              <pre className="card mono" style={{ padding: "1rem", margin: 0, whiteSpace: "pre-wrap" }}>
                {selected.code}
              </pre>
              <ResultPanel result={selected} />
            </div>
          ) : (
            <span style={{ color: "var(--text-muted)" }}>Select a submission to view details.</span>
          )}
        </div>
      </div>
    </div>
  );
};

export default HistoryPage;
