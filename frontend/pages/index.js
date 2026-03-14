import { useState, useEffect } from "react";
import { apiUrl } from "../lib/api";
import PdfUpload from "../components/PdfUpload";
import ChatInterface from "../components/ChatInterface";
import SummaryPanel from "../components/SummaryPanel";
import QuestionGenerator from "../components/QuestionGenerator";

export default function Home() {
  const [docId, setDocId] = useState(null);
  const [fileName, setFileName] = useState("");
  const [textLength, setTextLength] = useState(0);
  const [backendStatus, setBackendStatus] = useState("checking");

  useEffect(() => {
    fetch(apiUrl("/health"))
      .then((res) => {
        if (res.ok) {
          setBackendStatus("connected");
        } else {
          setBackendStatus("offline");
        }
      })
      .catch(() => setBackendStatus("offline"));
  }, []);

  const handleUploadSuccess = (id, name, length) => {
    setDocId(id);
    setFileName(name);
    setTextLength(length);
  };

  const handleDownloadTxt = () => {
    if (!docId) return;
    window.open(apiUrl(`/download/${docId}`), "_blank");
  };

  const handleDownloadPdf = () => {
    if (!docId) return;
    window.open(apiUrl(`/download-pdf/${docId}`), "_blank");
  };

  return (
    <div className="app-container">
      {/* Sidebar */}
      <div className="sidebar">
        <div>
          <h2 style={{ fontSize: "18px", fontWeight: 700, marginBottom: "4px" }}>
            PDF Q&A
          </h2>
          <p style={{ fontSize: "12px", color: "#64748b" }}>
            MCP + Groq (Llama 3.3 70B)
          </p>
        </div>

        <PdfUpload onUploadSuccess={handleUploadSuccess} />

        {docId && (
          <div className="card" style={{ padding: "10px 16px" }}>
            <p style={{ fontSize: "12px", color: "#94a3b8" }}>
              Loaded: <strong style={{ color: "#3b82f6" }}>{fileName}</strong>
            </p>
            <p style={{ fontSize: "11px", color: "#64748b" }}>
              {textLength.toLocaleString()} characters extracted
            </p>
          </div>
        )}

        <SummaryPanel docId={docId} />

        <QuestionGenerator docId={docId} />

        {docId && (
          <div className="card">
            <h3>Export Results</h3>
            <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
              <button className="btn btn-primary" onClick={handleDownloadPdf}>
                Download as PDF
              </button>
              <button className="btn btn-secondary" onClick={handleDownloadTxt}>
                Download as TXT
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Main chat area */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column" }}>
        <div className="header">
          <h1>Chat with your PDF</h1>
          <span
            className={`status-badge ${
              backendStatus === "connected"
                ? "status-connected"
                : backendStatus === "offline"
                ? "status-offline"
                : "status-checking"
            }`}
          >
            {backendStatus === "connected"
              ? "Backend Connected"
              : backendStatus === "offline"
              ? "Backend Offline"
              : "Checking..."}
          </span>
        </div>
        <ChatInterface docId={docId} />
      </div>
    </div>
  );
}
