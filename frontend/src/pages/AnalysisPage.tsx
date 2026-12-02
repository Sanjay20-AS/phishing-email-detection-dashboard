import { useState, type ChangeEvent, type FormEvent } from "react";
import { AnalysisResultView } from "../components/AnalysisResultView";
import { ApiError, submitManualEmail, uploadEmlFile } from "../services/api";
import type { EmailAnalysisResponse } from "../types/analysis";

const MAX_UPLOAD_BYTES = 2 * 1024 * 1024;

export function AnalysisPage() {
  const [mode, setMode] = useState<"upload" | "text">("upload");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const [sender, setSender] = useState("");
  const [recipient, setRecipient] = useState("");
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<EmailAnalysisResponse | null>(null);

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    setError(null);
    const file = event.target.files?.[0] ?? null;
    if (!file) {
      setSelectedFile(null);
      return;
    }
    if (!file.name.toLowerCase().endsWith(".eml")) {
      setSelectedFile(null);
      setError("Only .eml email files are supported.");
      return;
    }
    if (file.size === 0) {
      setSelectedFile(null);
      setError("Selected .eml file is empty.");
      return;
    }
    if (file.size > MAX_UPLOAD_BYTES) {
      setSelectedFile(null);
      setError("Selected file exceeds the 2 MB maximum upload limit.");
      return;
    }
    setSelectedFile(file);
  }

  async function handleUploadSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    if (!selectedFile) {
      setError("Please select a valid .eml file to analyze.");
      return;
    }
    setIsSubmitting(true);
    try {
      const res = await uploadEmlFile(selectedFile);
      setResult(res);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to analyze .eml file.");
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleManualSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    if (!sender.trim() || !subject.trim() || !body.trim()) {
      setError("Sender, subject, and email body are required.");
      return;
    }
    setIsSubmitting(true);
    try {
      const res = await submitManualEmail({
        sender: sender.trim(),
        recipient: recipient.trim() || undefined,
        subject: subject.trim(),
        body,
      });
      setResult(res);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to analyze email text.");
    } finally {
      setIsSubmitting(false);
    }
  }

  function handleReset() {
    setResult(null);
    setError(null);
    setSelectedFile(null);
    setSender("");
    setRecipient("");
    setSubject("");
    setBody("");
  }

  if (result) {
    return (
      <div className="mx-auto max-w-5xl">
        <AnalysisResultView result={result} onReset={handleReset} />
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-50">Email Phishing Analysis</h1>
        <p className="mt-1 text-xs text-slate-400">
          Metadata-only storage policy: raw email bodies and uploaded .eml files are processed in
          memory and never persisted by the backend.
        </p>
      </div>

      <div className="flex gap-2 border-b border-slate-800 pb-3">
        <button
          type="button"
          onClick={() => {
            setMode("upload");
            setError(null);
          }}
          className={`rounded-lg px-4 py-2 text-xs font-semibold transition ${
            mode === "upload"
              ? "bg-cyan-600 text-white"
              : "border border-slate-700 bg-slate-900 text-slate-300 hover:bg-slate-800"
          }`}
        >
          Upload .eml File
        </button>
        <button
          type="button"
          onClick={() => {
            setMode("text");
            setError(null);
          }}
          className={`rounded-lg px-4 py-2 text-xs font-semibold transition ${
            mode === "text"
              ? "bg-cyan-600 text-white"
              : "border border-slate-700 bg-slate-900 text-slate-300 hover:bg-slate-800"
          }`}
        >
          Manual Email Text
        </button>
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-lg border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200"
        >
          {error}
        </div>
      )}

      {mode === "upload" ? (
        <form
          onSubmit={handleUploadSubmit}
          className="space-y-5 rounded-xl border border-slate-800 bg-slate-900/70 p-6"
        >
          <div>
            <label htmlFor="eml-file" className="block text-xs font-medium text-slate-300">
              Select .eml Email File (max 2 MB)
            </label>
            <input
              id="eml-file"
              type="file"
              accept=".eml"
              onChange={handleFileChange}
              disabled={isSubmitting}
              className="mt-2 block w-full text-sm text-slate-300 file:mr-4 file:rounded-lg file:border-0 file:bg-cyan-600 file:px-4 file:py-2 file:text-xs file:font-semibold file:text-white hover:file:bg-cyan-500"
            />
          </div>

          {selectedFile && (
            <div className="flex items-center justify-between rounded-lg border border-slate-800 bg-slate-950/60 px-4 py-3 text-xs">
              <span className="text-slate-200">
                {selectedFile.name} ({(selectedFile.size / 1024).toFixed(1)} KB)
              </span>
              <button
                type="button"
                onClick={() => setSelectedFile(null)}
                className="text-rose-300 hover:text-rose-200"
              >
                Remove
              </button>
            </div>
          )}

          <button
            type="submit"
            disabled={isSubmitting}
            className="rounded-lg bg-cyan-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-cyan-500 disabled:opacity-60"
          >
            {isSubmitting ? "Analyzing .eml..." : "Analyze .eml File"}
          </button>
        </form>
      ) : (
        <form
          onSubmit={handleManualSubmit}
          noValidate
          className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/70 p-6"
        >
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label htmlFor="email-sender" className="block text-xs font-medium text-slate-300">
                Sender
              </label>
              <input
                id="email-sender"
                type="text"
                value={sender}
                onChange={(e) => setSender(e.target.value)}
                disabled={isSubmitting}
                placeholder="sender@example.test"
                className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2 text-sm text-slate-100 focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <div>
              <label htmlFor="email-recipient" className="block text-xs font-medium text-slate-300">
                Recipient (optional)
              </label>
              <input
                id="email-recipient"
                type="text"
                value={recipient}
                onChange={(e) => setRecipient(e.target.value)}
                disabled={isSubmitting}
                placeholder="analyst@example.test"
                className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2 text-sm text-slate-100 focus:border-cyan-500 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label htmlFor="email-subject" className="block text-xs font-medium text-slate-300">
              Subject
            </label>
            <input
              id="email-subject"
              type="text"
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              disabled={isSubmitting}
              placeholder="Email subject line"
              className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2 text-sm text-slate-100 focus:border-cyan-500 focus:outline-none"
            />
          </div>

          <div>
            <label htmlFor="email-body" className="block text-xs font-medium text-slate-300">
              Email Body
            </label>
            <textarea
              id="email-body"
              rows={7}
              value={body}
              onChange={(e) => setBody(e.target.value)}
              disabled={isSubmitting}
              placeholder="Paste email body content here..."
              className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2 text-sm text-slate-100 focus:border-cyan-500 focus:outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="rounded-lg bg-cyan-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-cyan-500 disabled:opacity-60"
          >
            {isSubmitting ? "Analyzing Email..." : "Analyze Email Text"}
          </button>
        </form>
      )}
    </div>
  );
}
