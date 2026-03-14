import { useState } from "react";
import { apiPost } from "../lib/api";

export default function QuestionGenerator({ docId }) {
  const [level, setLevel] = useState("Understanding");
  const [count, setCount] = useState(10);
  const [questions, setQuestions] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleGenerate = async () => {
    if (!docId || loading) return;
    setLoading(true);
    setError("");

    try {
      const data = await apiPost("/questions", { doc_id: docId, level, count });
      setQuestions(data.questions);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card">
      <h3>Generate Questions</h3>
      <div className="form-row">
        <div className="form-group">
          <label>Bloom Level</label>
          <select value={level} onChange={(e) => setLevel(e.target.value)}>
            <option value="Remembering">Remembering</option>
            <option value="Understanding">Understanding</option>
            <option value="Applying">Applying</option>
            <option value="Analyzing">Analyzing</option>
            <option value="Evaluating">Evaluating</option>
            <option value="Creating">Creating</option>
          </select>
        </div>
        <div className="form-group">
          <label>Count</label>
          <input
            type="number"
            value={count}
            onChange={(e) => setCount(parseInt(e.target.value) || 5)}
            min={1}
            max={30}
          />
        </div>
      </div>
      <button
        className="btn btn-primary"
        onClick={handleGenerate}
        disabled={!docId || loading}
      >
        {loading ? "Generating..." : "Generate Questions"}
      </button>
      {error && (
        <div className="result-panel" style={{ color: "#ef4444" }}>
          {error}
        </div>
      )}
      {questions && <div className="result-panel">{questions}</div>}
    </div>
  );
}
