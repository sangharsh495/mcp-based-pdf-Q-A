import { useState, useRef } from "react";
import { apiUpload } from "../lib/api";

export default function PdfUpload({ onUploadSuccess, disabled }) {
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [fileName, setFileName] = useState("");
  const [error, setError] = useState("");
  const fileInputRef = useRef(null);

  const handleFile = async (file) => {
    if (!file || !file.name.toLowerCase().endsWith(".pdf")) {
      setError("Please select a PDF file.");
      return;
    }

    setError("");
    setUploading(true);
    setFileName(file.name);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const data = await apiUpload("/upload", formData);
      onUploadSuccess(data.doc_id, file.name, data.text_length);
    } catch (err) {
      setError(err.message);
      setFileName("");
    } finally {
      setUploading(false);
    }
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    handleFile(file);
  };

  const onDragOver = (e) => {
    e.preventDefault();
    setDragOver(true);
  };

  const onDragLeave = () => setDragOver(false);

  const onClick = () => {
    if (!uploading) fileInputRef.current?.click();
  };

  const onFileChange = (e) => {
    const file = e.target.files[0];
    if (file) handleFile(file);
  };

  return (
    <div className="card">
      <h3>Upload PDF</h3>
      <div
        className={`upload-zone ${dragOver ? "drag-over" : ""}`}
        onDrop={onDrop}
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        onClick={onClick}
      >
        <div className="icon">📄</div>
        <p>{uploading ? "Uploading..." : "Drag & drop a PDF or click to browse"}</p>
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf"
          onChange={onFileChange}
          style={{ display: "none" }}
        />
      </div>
      {fileName && !error && (
        <div className="file-info">
          📎 {fileName}
        </div>
      )}
      {error && (
        <div className="file-info" style={{ color: "#ef4444", background: "#1c1917" }}>
          {error}
        </div>
      )}
    </div>
  );
}
