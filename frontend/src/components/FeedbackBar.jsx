import { useState } from "react";
import { submitFeedback } from "../api";

export default function FeedbackBar({ question, answer }) {
  const [helpful, setHelpful] = useState(null);
  const [comment, setComment] = useState("");
  const [saveQa, setSaveQa] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    if (helpful === null) return;
    setError("");
    try {
      await submitFeedback({
        helpful,
        comment,
        save_qa: saveQa,
        question: saveQa ? question : null,
        answer: saveQa ? answer : null,
      });
      setSubmitted(true);
    } catch (err) {
      setError(err.message);
    }
  }

  if (submitted) {
    return <p className="mt-3 text-xs text-emerald-700">Thanks for your feedback!</p>;
  }

  return (
    <form onSubmit={handleSubmit} className="mt-4 border-t border-slate-100 pt-3">
      <div className="flex flex-wrap items-center gap-2">
        <span className="text-xs text-slate-500">Was this helpful?</span>
        <button
          type="button"
          onClick={() => setHelpful(true)}
          className={`rounded-md px-2.5 py-1 text-xs font-medium ${
            helpful === true
              ? "bg-emerald-600 text-white"
              : "bg-slate-100 text-slate-700 hover:bg-slate-200"
          }`}
        >
          Helpful
        </button>
        <button
          type="button"
          onClick={() => setHelpful(false)}
          className={`rounded-md px-2.5 py-1 text-xs font-medium ${
            helpful === false
              ? "bg-rose-600 text-white"
              : "bg-slate-100 text-slate-700 hover:bg-slate-200"
          }`}
        >
          Not helpful
        </button>
      </div>

      {helpful !== null && (
        <div className="mt-2 space-y-2">
          <input
            type="text"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="Optional comment..."
            className="w-full rounded-md border border-slate-200 px-3 py-1.5 text-xs focus:border-indigo-400 focus:outline-none"
          />
          <label className="flex items-center gap-2 text-xs text-slate-600">
            <input
              type="checkbox"
              checked={saveQa}
              onChange={(e) => setSaveQa(e.target.checked)}
              className="rounded border-slate-300"
            />
            Save my question &amp; answer to help improve AskDocly
          </label>
          <button
            type="submit"
            className="rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-indigo-700"
          >
            Submit feedback
          </button>
          {error && <p className="text-xs text-red-600">{error}</p>}
        </div>
      )}
    </form>
  );
}
