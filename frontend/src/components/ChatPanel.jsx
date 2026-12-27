import { useState } from "react";
import Markdown from "react-markdown";
import { askQuestion } from "../api";
import FeedbackBar from "./FeedbackBar";

export default function ChatPanel({ hasDocuments }) {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [lastQuestion, setLastQuestion] = useState("");

  async function handleAsk(e) {
    e.preventDefault();
    const q = question.trim();
    if (!q) return;
    setError("");
    setLoading(true);
    setResult(null);
    setLastQuestion(q);
    try {
      const data = await askQuestion(q);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <h2 className="text-sm font-semibold text-slate-800">Ask a Question</h2>
      <form onSubmit={handleAsk} className="mt-3 flex flex-col gap-2 sm:flex-row">
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder={
            hasDocuments
              ? "Ask something from your uploaded notes..."
              : "Upload a document first..."
          }
          disabled={loading}
          className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
        />
        <button
          type="submit"
          disabled={loading || !question.trim()}
          className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-indigo-700 disabled:opacity-50"
        >
          {loading ? "Thinking..." : "Ask"}
        </button>
      </form>

      {error && (
        <p className="mt-3 rounded-md bg-red-50 px-3 py-2 text-xs text-red-700">{error}</p>
      )}

      {!loading && !result && !error && (
        <p className="mt-6 text-center text-xs text-slate-400">
          Answers are strictly grounded in your uploaded documents with page citations.
        </p>
      )}

      {result && (
        <div className="mt-4 rounded-lg border border-slate-100 bg-slate-50 p-4">
          <div className="mb-2 flex flex-wrap items-center gap-2 text-xs text-slate-500">
            <span className="rounded bg-slate-200 px-2 py-0.5 font-medium text-slate-700">
              {result.retrieval_mode}
            </span>
            <span>{result.latency_ms} ms</span>
            {result.refused && (
              <span className="rounded bg-amber-100 px-2 py-0.5 font-medium text-amber-800">
                Not in notes
              </span>
            )}
          </div>

          <div className="prose prose-sm max-w-none text-slate-800">
            <Markdown>{result.answer}</Markdown>
          </div>

          {result.citations?.length > 0 && (
            <div className="mt-4 space-y-2">
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Citations
              </p>
              {result.citations.map((c, idx) => (
                <div
                  key={idx}
                  className="rounded-md border border-slate-200 bg-white p-2.5 text-xs"
                >
                  <p className="font-semibold text-indigo-700">
                    {c.document} — Page {c.page}
                  </p>
                  <p className="mt-1 text-slate-600">"{c.snippet}"</p>
                </div>
              ))}
            </div>
          )}

          <FeedbackBar question={lastQuestion} answer={result.answer} />
        </div>
      )}
    </div>
  );
}
