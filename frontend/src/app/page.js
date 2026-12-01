"use client";

import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Home() {
  const [token, setToken] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [files, setFiles] = useState([]);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  async function request(path, options = {}) {
    const response = await fetch(`${API}${path}`, {
      ...options,
      headers: { ...(options.body instanceof FormData ? {} : { "Content-Type": "application/json" }), ...(token ? { Authorization: `Bearer ${token}` } : {}), ...options.headers },
    });
    const data = response.status === 204 ? null : await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data?.detail || "Request failed. Check the API connection and your account.");
    return data;
  }

  async function login(event) {
    event.preventDefault(); setBusy(true); setMessage("");
    try { const data = await request("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }); setToken(data.access_token); setMessage("Signed in. Your questions are scoped to your account."); }
    catch (error) { setMessage(error.message); }
    finally { setBusy(false); }
  }

  async function ask(event) {
    event.preventDefault(); if (!token) { setMessage("Sign in to ask a question."); return; }
    setBusy(true); setMessage(""); setAnswer(null);
    try { setAnswer(await request("/rag/ask", { method: "POST", body: JSON.stringify({ question }) })); }
    catch (error) { setMessage(error.message); }
    finally { setBusy(false); }
  }

  async function upload(event) {
    event.preventDefault(); if (!token || !files.length) return;
    setBusy(true); setMessage("");
    const body = new FormData(); [...files].forEach((file) => body.append("files", file));
    try { const data = await request("/rag/admin/documents", { method: "POST", body }); setMessage(`Indexed ${data.documents.length} document(s).`); setFiles([]); event.target.reset(); }
    catch (error) { setMessage(error.message); }
    finally { setBusy(false); }
  }

  return <main className="shell">
    <header className="topbar"><a className="brand" href="#top"><span className="brand-mark">V</span><span>VERITY<span className="brand-light"> / CAMPUS</span></span></a><div className="top-status"><i /> Evidence-grounded assistant</div></header>
    <section className="hero" id="top">
      <div className="eyebrow"><span>01</span> COLLEGE KNOWLEDGE, VERIFIED</div>
      <h1>Answers with<br /><em>evidence behind them.</em></h1>
      <p className="intro">Ask about your academic documents. Every answer is grounded in retrieved passages, linked to its source, and withheld when the evidence is not strong enough.</p>
      <div className="assurance"><span>✳</span><div><b>Hallucination-resistant by design</b><small>Retrieval threshold · cited claims · safe abstention</small></div></div>
    </section>
    <section className="workspace">
      <div className="section-head"><div><div className="eyebrow"><span>02</span> KNOWLEDGE ASSISTANT</div><h2>Ask your documents</h2></div><span className={`auth-chip ${token ? "signed" : ""}`}><i />{token ? "SIGNED IN" : "SIGN IN REQUIRED"}</span></div>
      {!token && <form className="login-card" onSubmit={login}><div className="card-title"><b>Sign in to your campus account</b><span>Secure, role-scoped access</span></div><div className="login-fields"><input type="email" required placeholder="Email address" value={email} onChange={(e) => setEmail(e.target.value)} /><input type="password" required placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} /><button disabled={busy}>SIGN IN <span>↗</span></button></div></form>}
      <form className="ask-card" onSubmit={ask}><label htmlFor="question">YOUR QUESTION</label><textarea id="question" minLength={3} maxLength={1000} required placeholder="e.g. What is the minimum attendance required for students?" value={question} onChange={(e) => setQuestion(e.target.value)} /><div className="ask-footer"><span>Answers use your permitted college and department sources.</span><button className="ask-button" disabled={busy || !token}>{busy ? "WORKING…" : "ASK VERITY"}<span>↗</span></button></div></form>
      {message && <div className="notice" role="status">{message}</div>}
      {answer && <article className={`answer-card ${answer.abstained ? "abstain" : ""}`}><div className="answer-heading"><span>{answer.abstained ? "EVIDENCE NOT SUFFICIENT" : "GROUNDED RESPONSE"}</span><span>{answer.abstained ? "SAFE ABSTENTION" : `CONFIDENCE ${Math.round(answer.confidence * 100)}%`}</span></div><p>{answer.answer}</p>{answer.citations.length > 0 && <div className="sources"><b>VERIFIED SOURCES</b>{answer.citations.map((source) => <div className="source" key={source.chunk_id}><span className="source-icon">↗</span><span>{source.source}<small>Page {source.page} · similarity {Math.round(source.similarity * 100)}%</small></span></div>)}</div>}<div className="trace">Evidence pass · {answer.retrieved_count} passage{answer.retrieved_count === 1 ? "" : "s"} retrieved</div></article>}
    </section>
    <section className="method"><div className="eyebrow"><span>03</span> BUILT TO STAY GROUNDED</div><div className="method-grid"><div><b>01 / RETRIEVE</b><p>Semantic search finds relevant, access-scoped passages from indexed PDFs.</p></div><div><b>02 / GROUND</b><p>The model is instructed to answer only from those passages and cite each claim.</p></div><div><b>03 / VERIFY</b><p>Unknown citations and uncited sentences fail closed. Weak evidence gets no guess.</p></div></div></section>
    {token && <section className="admin-area"><details><summary>Administrator · add source documents</summary><form className="upload-form" onSubmit={upload}><p>PDF files are split, embedded, and indexed for retrieval. Admin access is required.</p><input type="file" accept="application/pdf,.pdf" multiple onChange={(e) => setFiles(e.target.files)} /><button disabled={busy || !files.length}>INDEX PDFS</button></form></details></section>}
    <footer><span>SOURCE-GROUNDED ANSWERS</span><span>Grounded in sources. Honest about uncertainty.</span></footer>
  </main>;
}
