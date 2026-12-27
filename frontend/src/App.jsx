import { useEffect, useState } from "react";
import { deleteDocument, listDocuments } from "./api";
import ChatPanel from "./components/ChatPanel";
import DocumentList from "./components/DocumentList";
import UploadPanel from "./components/UploadPanel";

export default function App() {
  const [documents, setDocuments] = useState([]);
  const [loadingDocs, setLoadingDocs] = useState(true);
  const [error, setError] = useState("");

  async function refreshDocuments() {
    setError("");
    try {
      const docs = await listDocuments();
      setDocuments(docs);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoadingDocs(false);
    }
  }

  useEffect(() => {
    refreshDocuments();
  }, []);

  async function handleDelete(docId) {
    try {
      await deleteDocument(docId);
      setDocuments((prev) => prev.filter((d) => d.document_id !== docId));
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
          <div>
            <h1 className="text-lg font-bold text-indigo-700">AskDocly</h1>
            <p className="text-xs text-slate-500">Grounded Q&amp;A from your study notes</p>
          </div>
        </div>
      </header>

      <main className="mx-auto grid max-w-5xl gap-6 px-4 py-6 md:grid-cols-3">
        <div className="space-y-4 md:col-span-1">
          <UploadPanel onUploaded={refreshDocuments} />
          <DocumentList
            documents={documents}
            loading={loadingDocs}
            onDelete={handleDelete}
          />
          {error && (
            <p className="rounded-md bg-red-50 px-3 py-2 text-xs text-red-700">{error}</p>
          )}
        </div>

        <div className="md:col-span-2">
          <ChatPanel hasDocuments={documents.length > 0} />
        </div>
      </main>
    </div>
  );
}
