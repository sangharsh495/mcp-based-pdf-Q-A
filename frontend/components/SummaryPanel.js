import { useState } from "react";
import { apiPost } from "../lib/api";

export default function SummaryPanel({ docId }) {
  const [summary, setSummary] = useState("");
  const [style, setStyle] = useState("5");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSummarize = async () => {
    if (!docId || loading) return;
    setLoading(true);
    setError("");

    try {
      const data = await apiPost("/summarize", { doc_id: docId, style });
      setSummary(data.summary);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h3>Summarize</h3>
      <div className="form-row">
        <div className="form-group">
          <label>Style</label>
          <select value={style} onChange={(e) => setStyle(e.target.value)}>
            <option value="5">5 bullet points</option>
            <option value="10">10 bullet points</option>
            <option value="para">Paragraph</option>
          </select>
        </div>
      </div>
      <button
        className="btn btn-primary"
        onClick={handleSummarize}
        disabled={!docId || loading}
      >
        {loading ? "Summarizing..." : "Generate Summary"}
      </button>
      {error && (
        <div className="result-panel" style={{ color: "#ef4444" }}>
          {error}
        </div>
      )}
      {summary && <div className="result-panel">{summary}</div>}
    </div>
  );
}
