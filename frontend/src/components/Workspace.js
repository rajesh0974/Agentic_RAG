"use client";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { admin, shared, permitted } from "../lib/site";
import { api } from "../lib/client";
import Brand from "./Brand";
import Theme from "./Theme";
import { ImportUsers, Settings, Evaluation } from "./AdminTools";
import Sessions from "./Sessions";
import Notices from "./Notices";
import Push from "./Push";
import Chat, { History } from "./Chat";
import { ActionForm, Documents, Events, Users } from "./Management";
const names = {
  admin: "Overview",
  chat: "Chat",
  history: "History",
  calendar: "Calendar",
  notifications: "Notifications",
  profile: "Profile",
  faculty: "Department",
  coordinator: "Class workspace",
  new: "Publish notice",
  users: "Users",
  documents: "Documents",
  notices: "Notices",
  queries: "Queries",
  feedback: "Feedback",
  analytics: "Analytics",
  evaluation: "Evaluation",
  settings: "Settings",
};
const telugu = {
  Overview: "అవలోకనం",
  Chat: "చాట్",
  History: "చరిత్ర",
  Calendar: "క్యాలెండర్",
  Notifications: "నోటిఫికేషన్లు",
  Profile: "ప్రొఫైల్",
  Department: "విభాగం",
  Users: "వినియోగదారులు",
  Documents: "పత్రాలు",
  Notices: "ప్రకటనలు",
  Settings: "సెట్టింగులు",
  "Class workspace": "తరగతి",
};
function label(path) {
  if (/^coordinator\/notices\/\d+$/.test(path)) return "Class notice";
  return names[path.split("/").filter(Boolean).at(-1)] || "Chat";
}
async function load(path, user) {
  if (/^coordinator\/notices\/\d+$/.test(path)) {
    const items = await api("workspace/notices");
    return items.filter((n) => n.id === Number(path.split("/").at(-1)));
  }
  if (path === "history" || path.startsWith("chat/") || path === "chat")
    return api("workspace/messages");
  if (
    ["admin/notices", "notifications", "coordinator", "faculty"].includes(path)
  ) {
    const notices = await api("workspace/notices");
    const list =
      path === "faculty" && user.role === "hod"
        ? "auth/hod/department"
        : path === "coordinator" && user.role === "class_coordinator"
          ? "auth/coordinator/class/users"
          : null;
    return {
      notices,
      users: list ? (await api(list)).users : [],
      department: path === "faculty" ? await api("workspace/department") : null,
    };
  }
  if (["admin/settings", "admin/evaluation"].includes(path))
    return api("workspace/manage/" + path.split("/")[1]);
  if (path === "calendar") return api("workspace/events");
  if (path === "admin/users") {
    let users = [],
      total;
    do {
      const page = await api(
        "auth/admin/users?limit=100&offset=" + users.length,
      );
      users.push(...page.users);
      total = page.total;
      if (!page.users.length) break;
    } while (users.length < total);
    return users;
  }
  if (["admin/documents", "admin/queries", "admin/feedback"].includes(path))
    return api("workspace/" + path);
  if (["admin", "admin/analytics", "admin/evaluation"].includes(path))
    return api("workspace/admin/queries");
  return null;
}
export default function Workspace({ path }) {
  const router = useRouter();
  const [user, setUser] = useState(null),
    [data, setData] = useState(null),
    [ready, setReady] = useState(false),
    [error, setError] = useState(""),
    [te, setTe] = useState(false);
  const reload = useCallback(async () => {
    setError("");
    try {
      const me = await api("auth/me");
      if (me.must_change_password) {
        location.replace("/change-password");
        return;
      }
      const result = await load(path, me);
      setUser(me);
      setData(result);
      setReady(true);
    } catch (e) {
      setError(e.message);
    }
  }, [path]);
  useEffect(() => {
    reload();
    setTe(localStorage.getItem("campus-lang") === "te");
  }, [reload]);
  const tr = (x) => (te ? telugu[x] || x : x);
  let content;
  if (ready) {
    if (path === "chat" || path.startsWith("chat/"))
      content = <Chat messages={data} id={path.split("/")[1]} />;
    else if (/^coordinator\/notices\/\d+$/.test(path))
      content = data.length ? (
        <Notices items={data} user={user} reload={reload} />
      ) : (
        <p>Notice unavailable.</p>
      );
    else if (path === "history") content = <History messages={data} />;
    else if (path === "calendar")
      content = <Events items={data} user={user} reload={reload} />;
    else if (path === "admin/settings")
      content = <Settings data={data} reload={reload} />;
    else if (path === "admin/evaluation")
      content = <Evaluation data={data} reload={reload} />;
    else if (path === "profile")
      content = (
        <>
          <dl>
            {Object.entries({
              Name: user.student_name,
              Email: user.email,
              "Registration number": user.reg_no,
              Role: user.role,
              College: user.college,
              Department: user.department,
              Class: user.class_assignment,
            }).map(([k, v]) => (
              <div key={k}>
                <dt>{k}</dt>
                <dd>{v || "Unassigned"}</dd>
              </div>
            ))}
          </dl>
          <a href="/change-password">Change password ↗</a>
          <Sessions profile />
        </>
      );
    else if (path === "admin/users")
      content = (
        <>
          <ImportUsers reload={reload} />
          <Users users={data} role={user.role} reload={reload} />
        </>
      );
    else if (path === "admin/documents")
      content = <Documents items={data} reload={reload} />;
    else if (path === "coordinator/notices/new")
      content =
        user.role === "class_coordinator" ? (
          <ActionForm
            path="auth/coordinator/notices"
            transform={(d) => ({
              ...d,
              deadline: d.deadline ? new Date(d.deadline).toISOString() : null,
            })}
            label="Publish to my class"
            onDone={() => router.push("/coordinator")}
          >
            <label>
              Notice type
              <select name="category">
                {[
                  "Notice",
                  "Announcement",
                  "Timetable",
                  "Assignment",
                  "Workshop",
                  "Seminar",
                ].map((c) => (
                  <option key={c}>{c}</option>
                ))}
              </select>
            </label>
            <label>
              Deadline or start time
              <input type="datetime-local" name="deadline" />
            </label>
            <label>
              Notice title
              <input name="title" minLength={2} maxLength={200} required />
            </label>
            <label>
              Message
              <textarea name="body" maxLength={10000} required />
            </label>
          </ActionForm>
        ) : (
          <p>Class coordinators publish notices to their assigned classes.</p>
        );
    else if (
      ["coordinator", "faculty", "notifications", "admin/notices"].includes(
        path,
      )
    )
      content = (
        <>
          {path === "coordinator" && user.role === "class_coordinator" && (
            <a className="button primary" href="/coordinator/notices/new">
              Publish a class notice
            </a>
          )}
          {path === "notifications" && <Push reload={reload} />}
          {data.department && (
            <>
              <h2>Department documents</h2>
              {data.department.documents.length ? (
                data.department.documents.map((d) => (
                  <p key={d.version}>
                    {d.url ? (
                      <a href={d.url} target="_blank" rel="noreferrer">
                        {d.source} ↗
                      </a>
                    ) : (
                      d.source
                    )}
                  </p>
                ))
              ) : (
                <p>No department sources indexed.</p>
              )}
              {data.department.questions.length > 0 && (
                <>
                  <h3>Frequent department questions</h3>
                  {data.department.questions.map((q) => (
                    <p key={q.question}>
                      {q.question} · {q.count}
                    </p>
                  ))}
                </>
              )}
            </>
          )}
          <h2>Campus notices</h2>
          {!data.notices.length && <p>No notices for your campus scope.</p>}
          <Notices items={data.notices} user={user} reload={reload} />
          {["coordinator", "faculty"].includes(path) &&
            data.users.length > 0 && (
              <>
                <h3>Member directory</h3>
                <Users users={data.users} role={user.role} reload={reload} />
              </>
            )}
        </>
      );
    else if (["admin", "admin/analytics", "admin/evaluation"].includes(path)) {
      const abstained = data.filter((x) => x.abstained).length;
      content = (
        <>
          <div className="tiles">
            {[
              ["Questions", data.length],
              ["Grounded answers", data.length - abstained],
              ["Abstentions", abstained],
            ].map(([k, v]) => (
              <article key={k}>
                <small>{k}</small>
                <h2>{v}</h2>
              </article>
            ))}
          </div>
          <h3>Questions needing more evidence</h3>
          {abstained ? (
            data
              .filter((m) => m.abstained)
              .map((m) => (
                <p className="row" key={m.id}>
                  {m.question}
                </p>
              ))
          ) : (
            <p>No abstained answers recorded.</p>
          )}
        </>
      );
    } else
      content = (
        <>
          {!data.length && <p>No records yet.</p>}
          {data.map((m) => (
            <details key={m.id}>
              <summary>{m.question}</summary>
              <p>{m.answer || m.rating}</p>
              {m.trace && (
                <ol>
                  {m.trace.map((t, i) => (
                    <li key={i}>
                      {t.step} · {t.elapsed_ms} ms
                    </li>
                  ))}
                </ol>
              )}
              {path === "admin/feedback" && (
                <ActionForm
                  path={"workspace/manage/feedback/" + m.id}
                  method="PATCH"
                  label="Save review"
                  onDone={reload}
                >
                  <label>
                    Review status
                    <select name="status" defaultValue={m.status || "New"}>
                      {["New", "Investigating", "Fixed", "Not an error"].map(
                        (s) => (
                          <option key={s}>{s}</option>
                        ),
                      )}
                    </select>
                  </label>
                  <label>
                    Review notes
                    <textarea name="note" defaultValue={m.note || ""} />
                  </label>
                </ActionForm>
              )}
              <small>
                {new Date(m.created_at).toLocaleString()} ·{" "}
                {m.citations?.length || 0} citations
              </small>
              {m.citations?.map((c) => (
                <p key={c.chunk_id}>
                  {c.source} · Page {c.page}
                </p>
              ))}
            </details>
          ))}
        </>
      );
  }
  return (
    <>
      {ready && path !== "profile" && <Sessions />}
      <header className="bar">
        <Brand />
        <div className="actions">
          <button
            onClick={() => {
              setTe(!te);
              localStorage.setItem("campus-lang", te ? "en" : "te");
            }}
          >
            {te ? "English" : "తెలుగు"}
          </button>
          <Theme />
          <a className="button" href="/notifications">
            {tr("Notifications")}
          </a>
        </div>
      </header>
      <div className="shell">
        <aside className="sidebar">
          <small>WORKSPACE</small>
          <nav>
            {user &&
              [
                ...(user.role === "admin" ? admin : []),
                ...shared,
                "/faculty",
                "/coordinator",
              ]
                .filter((p) => permitted(p, user.role))
                .map((p) => (
                  <a
                    key={p}
                    aria-current={"/" + path === p ? "page" : undefined}
                    href={p}
                  >
                    {tr(label(p))}
                  </a>
                ))}
          </nav>
          {user && (
            <div className="usercard">
              <b>{user.student_name}</b>
              <small>{user.role.replace("_", " ")}</small>
              <button
                onClick={async () => {
                  try {
                    await api("auth/logout", "POST", {}, false);
                    location.replace("/login");
                  } catch (e) {
                    setError(e.message);
                  }
                }}
              >
                Sign out
              </button>
            </div>
          )}
        </aside>
        <main className="workmain">
          <div className="kicker">{user?.college || "CAMPUS WORKSPACE"}</div>
          <h1>{tr(label(path))}</h1>
          {error && (
            <div role="alert" className="error">
              {error} <button onClick={reload}>Retry</button>
            </div>
          )}
          {!ready && !error ? <p role="status">Loading workspace…</p> : content}
        </main>
      </div>
      {user && (
        <nav className="bottomtabs" aria-label="Mobile navigation">
          {["/chat", "/calendar", "/notifications", "/profile"].map((p) => (
            <a
              href={p}
              key={p}
              aria-current={"/" + path === p ? "page" : undefined}
            >
              {tr(label(p))}
            </a>
          ))}
        </nav>
      )}
    </>
  );
}
