import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listSubmissions, getSubmission, deleteSubmissions } from "../api/submission.api";
import SubmissionCard from "../components/history/SubmissionCard";
import ResultPanel from "../components/editor/ResultPanel";

const HistoryPage = () => {
  const [submissions, setSubmissions] = useState([]);
  const [selected, setSelected] = useState(null); // detail view
  const [loading, setLoading] = useState(true);

  // Bulk-delete selection state
  const [checkedIds, setCheckedIds] = useState(new Set());
  const [deleting, setDeleting] = useState(false);

  // Mobile: whether the detail drawer is open
  const [detailOpen, setDetailOpen] = useState(false);

  useEffect(() => {
    listSubmissions()
      .then((res) => setSubmissions(res.data))
      .finally(() => setLoading(false));
  }, []);

  const openDetail = async (id) => {
    const res = await getSubmission(id);
    setSelected(res.data);
    setDetailOpen(true); // auto-open on mobile
  };

  // Toggle individual card selection
  const toggleCheck = (id) => {
    setCheckedIds((prev) => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  };

  // Select all / deselect all toggle
  const toggleAll = () => {
    if (checkedIds.size === submissions.length) {
      setCheckedIds(new Set()); // deselect all
    } else {
      setCheckedIds(new Set(submissions.map((s) => s._id))); // select all
    }
  };

  // Bulk delete with confirmation guard
  const handleDelete = async () => {
    if (
      !window.confirm(
        `Delete ${checkedIds.size} submission(s)? This cannot be undone.`
      )
    )
      return;

    setDeleting(true);
    try {
      await deleteSubmissions([...checkedIds]);
      // Optimistically remove deleted items from state
      setSubmissions((prev) => prev.filter((s) => !checkedIds.has(s._id)));
      // If the currently-open detail was deleted, close the detail panel
      if (selected && checkedIds.has(selected._id)) {
        setSelected(null);
        setDetailOpen(false);
      }
      setCheckedIds(new Set());
    } finally {
      setDeleting(false);
    }
  };

  const allChecked = submissions.length > 0 && checkedIds.size === submissions.length;
  const someChecked = checkedIds.size > 0;

  return (
    <div
      style={{
        padding: "1.25rem 1.5rem",
        display: "flex",
        flexDirection: "column",
        gap: "1rem",
        minHeight: "100dvh",
      }}
    >
      {/* ── Header ── */}
      <header className="app-header" style={{ flexWrap: "wrap", gap: "0.75rem" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
          <h2>History</h2>

          {/* Select All / Deselect All */}
          {submissions.length > 0 && (
            <label
              style={{
                display: "flex",
                alignItems: "center",
                gap: "0.4rem",
                fontSize: "0.85rem",
                color: "var(--text-muted)",
                cursor: "pointer",
                userSelect: "none",
              }}
            >
              <input
                type="checkbox"
                checked={allChecked}
                onChange={toggleAll}
                style={{ accentColor: "var(--accent)", width: "1rem", height: "1rem", cursor: "pointer" }}
              />
              {allChecked ? "Deselect all" : "Select all"}
            </label>
          )}
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
          {someChecked && (
            <button className="btn btn-danger" onClick={handleDelete} disabled={deleting}>
              {deleting ? "Deleting…" : `Delete (${checkedIds.size})`}
            </button>
          )}
          <Link to="/editor" className="btn btn-ghost">
            ← Editor
          </Link>
        </div>
      </header>

      {/* ── Main workspace ── */}
      <div className="history-workspace">
        {/* Left — submission list */}
        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: "0.75rem", overflowY: "auto" }}>
          {loading && <span style={{ color: "var(--text-muted)" }}>Loading…</span>}
          {!loading && submissions.length === 0 && (
            <span style={{ color: "var(--text-muted)" }}>No submissions yet.</span>
          )}
          {submissions.map((s) => (
            <SubmissionCard
              key={s._id}
              submission={s}
              onClick={() => openDetail(s._id)}
              selected={checkedIds.has(s._id)}
              onSelect={() => toggleCheck(s._id)}
            />
          ))}
        </div>

        {/* Right — detail panel (always visible on desktop; toggle on mobile) */}
        <div style={{ flex: 1 }}>
          {/* Mobile: collapse/expand toggle for detail */}
          {selected && (
            <button
              className="stdin-toggle"
              style={{ marginBottom: "0.5rem", width: "100%" }}
              onClick={() => setDetailOpen((o) => !o)}
            >
              {detailOpen ? "▾ Hide detail" : "▸ Show detail"}
            </button>
          )}

          {selected ? (
            <div
              className="fade-in"
              style={{
                display: "flex",
                flexDirection: "column",
                gap: "0.75rem",
              }}
            >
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
