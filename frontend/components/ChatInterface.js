import { useState, useRef, useEffect } from "react";
import { apiPost } from "../lib/api";

export default function ChatInterface({ docId }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Reset chat when a new document is uploaded
  useEffect(() => {
    if (docId) {
      setMessages([]);
    }
  }, [docId]);

  const sendMessage = async () => {
    const question = input.trim();
    if (!question || !docId || loading) return;

    const userMsg = { role: "user", text: question };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const data = await apiPost("/ask", { doc_id: docId, question });
      setMessages((prev) => [
        ...prev,
        { role: "ai", text: data.answer, toolsUsed: data.tools_used },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "ai", text: `Error: ${err.message}` },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const onKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  if (!docId) {
    return (
      <div className="main-area">
        <div className="empty-state">
          <div className="icon">📚</div>
          <p>Upload a PDF to start asking questions</p>
        </div>
      </div>
    );
  }

  return (
    <div className="main-area">
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="empty-state">
            <div className="icon">💬</div>
            <p>Ask a question about your document</p>
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`message message-${m.role}`}>
            <span className="message-label">
              {m.role === "user" ? "You" : "AI"}
            </span>
            <div className="message-bubble">{m.text}</div>
            {m.toolsUsed && m.toolsUsed.length > 0 && (
              <div>
                {m.toolsUsed.map((tool, j) => (
                  <span key={j} className="tool-badge">
                    MCP: {tool}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="message message-ai">
            <span className="message-label">AI</span>
            <div className="message-bubble">
              <div className="loading-dots">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      <div className="chat-input-area">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={onKeyDown}
          placeholder="Ask something about your PDF..."
          disabled={loading}
        />
        <button
          className="send-btn"
          onClick={sendMessage}
          disabled={loading || !input.trim()}
        >
          Send
        </button>
      </div>
    </div>
  );
}
