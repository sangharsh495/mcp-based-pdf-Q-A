# PDF Q&A with MCP + Groq

A modern web application that allows users to upload PDF documents and interact with them using AI. The system leverages the **Model Context Protocol (MCP)** for robust PDF text extraction and **Groq (Llama 3.3 70B)** for high-speed, intelligent document analysis.

## 🚀 Features

- **PDF Interaction**: Extract text and ask specific questions about your documents.
- **Smart Summarization**: Generate concise summaries in different styles (Concise, Detailed, Bullet Points).
- **Question Generation**: Automatically generate study or review questions (Easy, Medium, Hard).
- **Export Options**: Download your AI-generated insights as a plain text file or a professionally formatted PDF report.
- **Real-time Processing**: Fast text extraction via a dedicated MCP server.

## 🛠️ Tech Stack

### Frontend
- **Framework**: [Next.js 14](https://nextjs.org/) (React)
- **Styling**: Vanilla CSS (Premium, responsive design)
- **State Management**: React Hooks

### Backend
- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) (Python)
- **Runtime**: [Uvicorn](https://www.uvicorn.org/)
- **PDF Generation**: [FPDF2](https://py-pdf.github.io/fpdf2/)
- **File Handling**: Aiofiles for asynchronous I/O

### AI & Protocol
- **Intelligence**: [Groq Cloud](https://groq.com/) (Llama-3.3-70b-versatile)
- **Protocol**: [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
- **MCP Server**: Custom Node.js/TypeScript server using `pdf-parse`

## 🔄 Workflow

1.  **Upload**: The user uploads a PDF via the Next.js frontend.
2.  **Extraction**: The FastAPI backend routes the file to a dedicated **MCP Server**.
3.  **MCP Interaction**: The MCP server handles the heavy lifting of parsing the PDF and returns clean text to the backend.
4.  **AI Analysis**: The backend sends the extracted text and user prompts to **Groq**.
5.  **Output**: Results are streamed back to the frontend and can be exported as a report.

## 📦 Installation & Setup

### 1. MCP Server
```bash
cd mcp-server
npm install
npm run build
```

### 2. Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```

## 📄 License

This project is open-source and available under the MIT License.