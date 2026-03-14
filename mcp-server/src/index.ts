import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { CallToolRequestSchema, ListToolsRequestSchema } from "@modelcontextprotocol/sdk/types.js";
import fs from "fs";
// @ts-ignore
import _pdfParse from "pdf-parse";

const pdfParse = (_pdfParse as any);

const server = new Server({
    name: "pdf-reader",
    version: "1.0.0",
}, {
    capabilities: { tools: {} },
});

server.setRequestHandler(ListToolsRequestSchema, async () => ({
    tools: [{
        name: "read_pdf_text",
        description: "Extracts text from a local PDF file",
        inputSchema: {
            type: "object",
            properties: {
                path: { type: "string", description: "The absolute path to the PDF file" }
            },
            required: ["path"],
        },
    }],
}));

server.setRequestHandler(CallToolRequestSchema, async (request) => {
    if (request.params.name === "read_pdf_text") {
        const path = request.params.arguments?.path as string;
        try {
            const dataBuffer = fs.readFileSync(path);
            const data = await pdfParse(dataBuffer);
            return {
                content: [{ type: "text", text: data.text }]
            };
        } catch (error: any) {
            return {
                content: [{ type: "text", text: `Error reading PDF: ${error.message}` }],
                isError: true
            };
        }
    }
    throw new Error("Tool not found");
});

async function main() {
    const transport = new StdioServerTransport();
    await server.connect(transport);
}

main().catch(console.error);
