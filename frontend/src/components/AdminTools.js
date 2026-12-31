"use client";
import { useState } from "react";
import { api } from "../lib/client";
import { ActionForm } from "./Management";
export function ImportUsers({ reload }) {
  const [csv, setCsv] = useState(""),
    [preview, setPreview] = useState(null),
    [message, setMessage] = useState(""),
    [busy, setBusy] = useState(false);
  async function submit(confirm) {
    setBusy(true);
    try {
      const result = await api("workspace/manage/import", "POST", {
        csv,
        confirm,
      });
      setPreview(result);
      setMessage(
        confirm
          ? "Imported " + result.imported + " accounts."
          : "Preview ready.",
      );
      if (result.imported) {
        setCsv("");
        reload();
      }
    } catch (e) {
      setMessage(e.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <details>
      <summary>Import users from CSV</summary>
      <p>
        Include student_name, reg_no, college, department, course,
        class_assignment, phone, email, role and a temporary password in the
        password column.
      </p>
      <label>
        CSV file
        <input
          type="file"
          accept=".csv,text/csv"
          onChange={async (e) => {
            setCsv((await e.target.files[0]?.text()) || "");
            setPreview(null);
            setMessage("");
          }}
        />
      </label>
      <button disabled={!csv || busy} onClick={() => submit(false)}>
        Preview rows
      </button>
      {preview && (
        <p>
          {preview.valid} valid rows ·{" "}
          {preview.errors.map((e) => "Row " + e.row + " " + e.error).join(". ")}
        </p>
      )}
      {csv && preview?.valid > 0 && !preview.errors.length && (
        <button disabled={busy} onClick={() => submit(true)}>
          Confirm import
        </button>
      )}
      <p role="status">{message}</p>
    </details>
  );
}
export function Settings({ data, reload }) {
  return (
    <>
      <ActionForm
        label="Save retrieval settings"
        path="workspace/manage/settings"
        onDone={reload}
      >
        <label>
          Minimum retrieval similarity
          <input
            name="min_similarity"
            type="number"
            required
            min="0"
            max="1"
            step="0.01"
            defaultValue={data.min_similarity}
          />
        </label>
      </ActionForm>
      <dl>
        {Object.entries({
          "PDF upload limit": data.max_file_mb + " MB per file",
          "Maximum files per upload": data.max_files,
          "Email recovery": data.recovery_enabled ? "Enabled" : "Unconfigured",
          "Device push": data.push_enabled ? "Enabled" : "Unconfigured",
        }).map(([k, v]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd>{v}</dd>
          </div>
        ))}
      </dl>
    </>
  );
}
export function Evaluation({ data, reload }) {
  return (
    <>
      <h2>Source and abstention checks</h2>
      <p>
        Enter one test per line. Separate the question and expected document
        name with a tab. Leave the document blank for questions that should
        abstain.
      </p>
      <ActionForm
        path="workspace/manage/evaluation"
        label="Run evaluation"
        onDone={reload}
        transform={(d) => ({
          cases: d.cases
            .trim()
            .split("\n")
            .map((line) => {
              const [question, expected_source = ""] = line.split("\t");
              return { question, expected_source };
            }),
        })}
      >
        <label>
          Evaluation questions
          <textarea required name="cases" />
        </label>
      </ActionForm>
      {data ? (
        <>
          <small>{new Date(data.ran_at).toLocaleString()}</small>
          {data.results.map((r, i) => (
            <article key={i} className="row">
              <strong>
                {r.passed ? "Pass" : "Review"} · {r.question}
              </strong>
              <p>
                {r.sources.join(", ") || "Abstained"} · {r.latency_ms} ms
              </p>
            </article>
          ))}
        </>
      ) : (
        <p>No evaluation run yet.</p>
      )}
    </>
  );
}
