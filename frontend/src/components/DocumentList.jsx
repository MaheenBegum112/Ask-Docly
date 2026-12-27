export default function DocumentList({ documents, loading, onDelete }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <h2 className="text-sm font-semibold text-slate-800">Your Session Documents</h2>
      {loading ? (
        <p className="mt-3 text-xs text-slate-500">Loading documents...</p>
      ) : documents.length === 0 ? (
        <p className="mt-3 text-xs text-slate-500">
          No documents uploaded yet. Upload a PDF or image to get started.
        </p>
      ) : (
        <ul className="mt-3 space-y-2">
          {documents.map((doc) => (
            <li
              key={doc.document_id}
              className="flex items-center justify-between gap-2 rounded-lg border border-slate-100 bg-slate-50 px-3 py-2"
            >
              <div className="min-w-0">
                <p className="truncate text-sm font-medium text-slate-800">{doc.filename}</p>
                <p className="text-xs text-slate-500">
                  {doc.pages} {doc.pages === 1 ? "page" : "pages"} · {doc.chunks} chunks
                </p>
              </div>
              <button
                onClick={() => onDelete(doc.document_id)}
                className="shrink-0 rounded-md px-2 py-1 text-xs font-medium text-red-600 hover:bg-red-50"
              >
                Delete
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
