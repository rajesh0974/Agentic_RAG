"use client";
import { useEffect, useRef, useState } from "react";
import { api } from "../lib/client";

export function History({ messages }) {
  const [search, set] = useState("");
  const sessions = new Map();
  for (const m of messages)
    if (
      m.question.toLowerCase().includes(search.toLowerCase()) &&
      !sessions.has(m.session_id)
    )
      sessions.set(m.session_id, m);
  return (
    <>
      <label>
        Search your conversations
        <input
          type="search"
          value={search}
          onChange={(e) => set(e.target.value)}
        />
      </label>
      {[...sessions.values()].map((m) => (
        <a className="row" key={m.id} href={"/chat/" + m.session_id}>
          <b>{m.question}</b>
          <small>
            {new Date(m.created_at).toLocaleDateString()} · Continue ↗
          </small>
        </a>
      ))}
      {!sessions.size && <p>No matching conversations.</p>}
    </>
  );
}
export default function Chat({ messages, id }) {
  const [turns, setTurns] = useState(() =>
      messages.filter((m) => m.session_id === id).reverse(),
    ),
    [question, setQuestion] = useState(""),
    [busy, setBusy] = useState(false),
    [status, setStatus] = useState(""),
    [language, setLang] = useState("en-IN"),
    [listening, mic] = useState(false);
  const session = useRef(id),
    recognition = useRef(null),
    field = useRef(null);
  useEffect(() => {
    const focus = (e) => {
      if (
        e.key === "/" &&
        !["TEXTAREA", "INPUT"].includes(document.activeElement.tagName)
      ) {
        e.preventDefault();
        field.current?.focus();
      }
    };
    window.addEventListener("keydown", focus);
    return () => {
      window.removeEventListener("keydown", focus);
      recognition.current?.abort();
      window.speechSynthesis?.cancel();
    };
  }, []);
  function voice() {
    if (listening) {
      recognition.current.stop();
      return;
    }
    const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Speech) {
      setStatus(
        "Speech input is unavailable in this browser. Type your question below.",
      );
      return;
    }
    const r = new Speech();
    recognition.current = r;
    r.lang = language;
    r.onresult = (e) =>
      setQuestion((q) => (q + " " + e.results[0][0].transcript).trim());
    r.onerror = (e) =>
      setStatus(
        "Microphone unavailable (" + e.error + "). You can type your question.",
      );
    r.onend = () => mic(false);
    try {
      r.start();
      mic(true);
    } catch {
      setStatus("Could not start microphone.");
    }
  }
  async function send(e) {
    e.preventDefault();
    if (busy) return;
    setBusy(true);
    setStatus("");
    try {
      const body = await api("workspace/stream", "POST", {
        question,
        session_id: session.current || null,
      });
      const reader = body.pipeThrough(new TextDecoderStream()).getReader();
      let buffer = "",
        m;
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += value;
        let i;
        while ((i = buffer.indexOf("\n\n")) >= 0) {
          const [event, payload] = JSON.parse(buffer.slice(6, i));
          buffer = buffer.slice(i + 2);
          if (event === "step") setStatus(payload);
          else if (event === "error") throw Error(payload);
          else if (event === "answer") m = payload;
        }
      }
      if (!m)
        throw Error(
          "The response was interrupted. Check your history before retrying.",
        );
      setStatus("");
      session.current = m.session_id;
      window.history.replaceState(null, "", "/chat/" + m.session_id);
      setTurns((s) => [...s, m]);
      setQuestion("");
    } catch (e) {
      setStatus(e.message);
    } finally {
      setBusy(false);
    }
  }
  async function rate(id, rating) {
    try {
      await api("workspace/feedback", "POST", { message_id: id, rating });
      setStatus("Feedback received.");
    } catch (e) {
      setStatus(e.message);
    }
  }
  return (
    <>
      <div className="between">
        <small>DOCUMENT ASSISTANT</small>
        <a href="/chat">New chat +</a>
      </div>
      {!turns.length && (
        <section className="chatintro">
          <h2>What would you like to know?</h2>
          <p>Ask about your syllabus, exam rules or academic regulations.</p>
          {[
            "What are the attendance rules?",
            "How are internal exams assessed?",
          ].map((q) => (
            <button
              key={q}
              onClick={() => {
                setQuestion(q);
                field.current.focus();
              }}
            >
              {q}
            </button>
          ))}
        </section>
      )}
      <div aria-live="polite">
        {turns.map((m) => (
          <article className="turn" key={m.id}>
            <p className="bubble">{m.question}</p>
            <small className={m.abstained ? "amber" : "verified"}>
              {m.abstained ? "INSUFFICIENT EVIDENCE" : "GROUNDED ANSWER"}
            </small>
            <p className="preserve">{m.answer}</p>
            {m.citations.map((c) => (
              <details key={c.chunk_id}>
                <summary>
                  {c.source} · Page {c.page}
                </summary>
                <p>
                  Passage {c.chunk_id} · Similarity{" "}
                  {Math.round(c.similarity * 100)}%
                </p>
                {c.indexed && (
                  <small>
                    Indexed {new Date(c.indexed).toLocaleDateString()}
                  </small>
                )}
                {c.passage && <blockquote>{c.passage}</blockquote>}
                {c.url && (
                  <a href={c.url} target="_blank" rel="noreferrer">
                    Open PDF ↗
                  </a>
                )}
              </details>
            ))}
            <div className="actions">
              {(m.abstained
                ? ["missing source"]
                : ["helpful", "incorrect"]
              ).map((v) => (
                <button key={v} onClick={() => rate(m.id, v)}>
                  {v}
                </button>
              ))}
              <button
                onClick={() => {
                  if (!window.speechSynthesis) {
                    setStatus("Speech playback unavailable.");
                    return;
                  }
                  const u = new SpeechSynthesisUtterance(m.answer);
                  u.lang = language;
                  window.speechSynthesis.speak(u);
                }}
              >
                Read aloud
              </button>
            </div>
          </article>
        ))}
      </div>
      <form onSubmit={send}>
        <label>
          Your question
          <textarea
            ref={field}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            required
            minLength={3}
            maxLength={1000}
            onKeyDown={(e) => {
              if (
                e.key === "Enter" &&
                !e.shiftKey &&
                !e.nativeEvent.isComposing
              ) {
                e.preventDefault();
                e.currentTarget.form.requestSubmit();
              }
            }}
          />
        </label>
        <div className="actions">
          <select
            aria-label="Speech language"
            value={language}
            onChange={(e) => setLang(e.target.value)}
          >
            <option value="en-IN">English</option>
            <option value="te-IN">తెలుగు</option>
          </select>
          <button type="button" onClick={voice}>
            {listening ? "Stop recording" : "Microphone"}
          </button>
          <button disabled={busy} className="primary">
            {busy ? "Checking sources…" : "Send ↗"}
          </button>
        </div>
      </form>
      <p role="status">{status}</p>
    </>
  );
}
