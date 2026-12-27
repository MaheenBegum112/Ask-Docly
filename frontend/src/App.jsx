import { useEffect, useRef, useState } from "react";
import { deleteDocument, listDocuments } from "./api";
import ChatPanel from "./components/ChatPanel";
import DocumentList from "./components/DocumentList";
import UploadPanel from "./components/UploadPanel";

export default function App() {
  const [documents, setDocuments] = useState([]);
  const [loadingDocs, setLoadingDocs] = useState(true);
  const [error, setError] = useState("");
  const workspaceRef = useRef(null);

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

  function scrollToWorkspace() {
    workspaceRef.current?.scrollIntoView({ behavior: "smooth" });
  }

  return (
    <div className="min-h-screen bg-white text-slate-900">
      {/* Top Navbar */}
      <header className="sticky top-0 z-10 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
          <div className="flex items-center gap-6">
            <a href="#top" className="flex items-center gap-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-600 text-sm font-bold text-white shadow-sm">
                A
              </span>
              <span className="text-base font-bold text-blue-600">AskDocly</span>
            </a>
            <nav className="hidden items-center gap-5 text-sm font-medium text-slate-600 sm:flex">
              <a href="#top" className="text-blue-600">
                Home
              </a>
              <a href="#workspace" className="hover:text-slate-900">
                Workspace
              </a>
              <a href="#features" className="hover:text-slate-900">
                How It Works
              </a>
            </nav>
          </div>

          <button
            onClick={scrollToWorkspace}
            className="rounded-lg bg-blue-600 px-4 py-1.5 text-sm font-medium text-white shadow-sm transition hover:bg-blue-700"
          >
            Start Studying
          </button>
        </div>
      </header>

      {/* Hero Section */}
      <section id="top" className="border-b border-slate-100 bg-slate-50/70 px-4 py-14 text-center">
        <div className="mx-auto max-w-2xl">
          <div className="mx-auto mb-5 flex h-12 w-12 items-center justify-center rounded-xl bg-blue-100 text-blue-600">
            <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
            </svg>
          </div>
          <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 sm:text-4xl">
            Study Notes Made
            <span className="block text-blue-600">Simple &amp; Grounded</span>
          </h1>
          <p className="mt-3 text-sm leading-relaxed text-slate-600 sm:text-base">
            Upload your PDFs or lecture images, ask questions, and get answers strictly from your
            notes—complete with document names and page citations.
          </p>
          <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
            <button
              onClick={scrollToWorkspace}
              className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700"
            >
              Upload Notes
            </button>
            <a
              href="#features"
              className="rounded-lg border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50"
            >
              How It Works
            </a>
          </div>
        </div>
      </section>

      {/* Main Workspace */}
      <main id="workspace" ref={workspaceRef} className="mx-auto max-w-6xl px-4 py-10">
        <div className="grid gap-6 md:grid-cols-3">
          <div className="space-y-4 md:col-span-1">
            <UploadPanel onUploaded={refreshDocuments} />
            <DocumentList
              documents={documents}
              loading={loadingDocs}
              onDelete={handleDelete}
            />
            {error && (
              <p className="rounded-lg bg-red-50 px-3 py-2 text-xs text-red-700">{error}</p>
            )}
          </div>

          <div className="md:col-span-2">
            <ChatPanel hasDocuments={documents.length > 0} />
          </div>
        </div>
      </main>

      {/* 3-Card Feature Strip */}
      <section id="features" className="border-t border-slate-100 bg-slate-50/60 px-4 py-12">
        <div className="mx-auto max-w-6xl">
          <div className="text-center">
            <h2 className="text-xl font-bold text-slate-900 sm:text-2xl">
              Three Ways AskDocly Helps You Study
            </h2>
            <p className="mt-1 text-sm text-slate-600">
              Built for accuracy, citations, and zero hallucinations
            </p>
          </div>

          <div className="mt-8 grid gap-5 sm:grid-cols-3">
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
                <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
              </div>
              <h3 className="text-sm font-bold text-slate-900">PDF, Tables &amp; OCR</h3>
              <p className="mt-1 text-xs leading-relaxed text-slate-600">
                Extracts text page by page, keeps table rows with their headers, and runs OCR on
                scanned pages or images.
              </p>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-lg bg-amber-50 text-amber-600">
                <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </div>
              <h3 className="text-sm font-bold text-slate-900">Hybrid Search &amp; Rerank</h3>
              <p className="mt-1 text-xs leading-relaxed text-slate-600">
                Combines BM25 keyword search and semantic embeddings with Reciprocal Rank Fusion and
                cross-encoder reranking.
              </p>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-50 text-emerald-600">
                <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h3 className="text-sm font-bold text-slate-900">Verified Citations</h3>
              <p className="mt-1 text-xs leading-relaxed text-slate-600">
                Every cited page is checked against retrieved chunks. If it&apos;s not in your
                notes, AskDocly clearly refuses.
              </p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
