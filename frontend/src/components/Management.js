"use client";
import { useState } from "react";
import { api } from "../lib/client";
import { DetailsFields } from "./Auth";
export function ActionForm({
  path,
  method = "POST",
  multipart,
  children,
  label,
  onDone,
  transform,
}) {
  const [busy, set] = useState(false),
    [msg, note] = useState("");
  return (
    <form
      onSubmit={async (e) => {
        e.preventDefault();
        const form = e.currentTarget;
        const fd = new FormData(form);
        let body = multipart ? fd : Object.fromEntries(fd);
        if (!multipart && body.class_assignment === "")
          delete body.class_assignment;
        set(true);
        note("");
        try {
          const result = await api(
            path,
            method,
            transform ? transform(body) : body,
          );
          form.reset();
          note("Saved successfully.");
          onDone?.(result);
        } catch (err) {
          note(err.message);
        } finally {
          set(false);
        }
      }}
    >
      {children}
      <button className="primary" disabled={busy}>
        {busy ? "Saving…" : label}
      </button>
      {msg && <span role="status">{msg}</span>}
    </form>
  );
}
export function Users({ users, role, reload }) {
  const [search, set] = useState("");
  return (
    <>
      {role === "admin" && (
        <details>
          <summary>Create staff account</summary>
          <ActionForm
            path="auth/admin/users"
            label="Create staff account"
            onDone={reload}
          >
            <DetailsFields />
            <label>
              Role
              <select name="role">
                <option>faculty</option>
                <option>class_coordinator</option>
                <option>hod</option>
              </select>
            </label>
            <label>
              Temporary password
              <input
                name="password"
                type="password"
                minLength={8}
                maxLength={128}
                required
              />
            </label>
          </ActionForm>
        </details>
      )}
      <label>
        Find a user
        <input
          type="search"
          value={search}
          onChange={(e) => set(e.target.value)}
        />
      </label>
      {users
        .filter((u) =>
          (u.student_name + " " + u.email + " " + u.reg_no)
            .toLowerCase()
            .includes(search.toLowerCase()),
        )
        .map((u) => (
          <details key={u.id}>
            <summary>
              {u.student_name} · {u.role.replace("_", " ")}
            </summary>
            <p>
              {u.email} · {u.department} · {u.class_assignment || "Unassigned"}{" "}
              · {u.is_active ? "Active" : "Inactive"}
            </p>
            {role === "admin" && (
              <>
                <ActionForm
                  path={"auth/admin/users/" + u.id + "/role"}
                  method="PATCH"
                  onDone={reload}
                  label="Update role"
                >
                  <label>
                    Role
                    <select name="role" defaultValue={u.role}>
                      {[
                        "student",
                        "faculty",
                        "class_coordinator",
                        "hod",
                        "admin",
                      ].map((r) => (
                        <option key={r}>{r}</option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Class assignment
                    <input
                      name="class_assignment"
                      defaultValue={u.class_assignment || ""}
                    />
                  </label>
                </ActionForm>
                <ActionForm
                  path={"auth/admin/users/" + u.id + "/status"}
                  method="PATCH"
                  transform={() => ({ is_active: !u.is_active })}
                  onDone={reload}
                  label={
                    u.is_active ? "Deactivate account" : "Activate account"
                  }
                />
              </>
            )}
            {role === "hod" &&
              ["class_coordinator", "faculty"].includes(u.role) && (
                <ActionForm
                  path={"auth/hod/users/" + u.id + "/class-assignment"}
                  method="PATCH"
                  onDone={reload}
                  label="Assign class"
                >
                  <label>
                    Class assignment
                    <input required name="class_assignment" minLength={2} />
                  </label>
                </ActionForm>
              )}
          </details>
        ))}
    </>
  );
}
export function Documents({ items, reload }) {
  return (
    <>
      <h2>Index academic PDFs</h2>
      <ActionForm
        path="rag/admin/documents"
        multipart
        label="Index documents"
        onDone={reload}
      >
        <label>
          PDF documents (up to 10, 25 MB each)
          <input
            type="file"
            accept=".pdf,application/pdf"
            name="files"
            multiple
            required
          />
        </label>
        <div className="tiles">
          {["college", "department", "regulation", "academic_year"].map((k) => (
            <label key={k}>
              {k.replace("_", " ")}
              <input name={k} />
            </label>
          ))}
        </div>
      </ActionForm>
      <h3>Indexed sources</h3>
      {items.filter((d) => !d.superseded).length > 1 && (
        <details>
          <summary>Supersede an older document</summary>
          <ActionForm
            label="Confirm replacement"
            path="workspace/manage/supersede"
            onDone={reload}
          >
            {[
              ["previous", "Older version"],
              ["replacement", "Use for new answers"],
            ].map(([key, label]) => (
              <label key={key}>
                {label}
                <select name={key} required defaultValue="">
                  <option disabled value="">
                    Select a version
                  </option>
                  {items
                    .filter((d) => !d.superseded)
                    .map((d) => (
                      <option key={d.version} value={d.version}>
                        {d.source} · {d.version.slice(0, 8)}
                      </option>
                    ))}
                </select>
              </label>
            ))}
          </ActionForm>
        </details>
      )}
      {items.map((d) => (
        <p key={d.version} className="row">
          {d.source}
          <small>
            {d.superseded ? "Superseded" : "Active"} · {d.passages} passages ·{" "}
            {new Date(d.indexed).toLocaleDateString()}
          </small>
        </p>
      ))}
      {!items.length && <p>No documents indexed.</p>}
    </>
  );
}
export function Events({ items, user, reload }) {
  return (
    <>
      {["admin", "hod", "class_coordinator"].includes(user.role) && (
        <details>
          <summary>Add academic event</summary>
          <ActionForm
            path="workspace/events"
            transform={(d) => ({
              ...d,
              starts: new Date(d.starts).toISOString(),
            })}
            label="Publish event"
            onDone={reload}
          >
            <label>
              Title
              <input required minLength={2} name="title" />
            </label>
            <label>
              Start time
              <input required type="datetime-local" name="starts" />
            </label>
            <label>
              Type
              <select name="category">
                {[
                  "Exam",
                  "Deadline",
                  "Workshop",
                  "Seminar",
                  "Assignment",
                  "Event",
                ].map((t) => (
                  <option key={t}>{t}</option>
                ))}
              </select>
            </label>
          </ActionForm>
        </details>
      )}
      {items.length === 0 && <p>No academic events scheduled.</p>}
      {[...items]
        .sort((a, b) => Date.parse(a.starts) - Date.parse(b.starts))
        .map((e) => (
          <article className="row" key={e.id}>
            <small>
              {new Date(e.starts).toLocaleString()} · {e.category}
            </small>
            <h3>{e.title}</h3>
            {(user.role === "admin" ||
              (user.role === "hod" && e.department === user.department) ||
              (user.role === "class_coordinator" &&
                e.class_assignment === user.class_assignment &&
                e.department === user.department)) && (
              <details>
                <summary>Edit event</summary>
                <ActionForm
                  method="PATCH"
                  path={"workspace/events/" + e.id}
                  label="Save event"
                  onDone={reload}
                  transform={(d) => ({
                    ...d,
                    starts: new Date(d.starts).toISOString(),
                  })}
                >
                  <label>
                    Title
                    <input name="title" required defaultValue={e.title} />
                  </label>
                  <label>
                    Start
                    <input
                      type="datetime-local"
                      name="starts"
                      required
                      defaultValue={new Date(
                        Date.parse(e.starts) -
                          new Date(e.starts).getTimezoneOffset() * 60000,
                      )
                        .toISOString()
                        .slice(0, 16)}
                    />
                  </label>
                  <label>
                    Type
                    <select name="category" defaultValue={e.category}>
                      {[
                        ...new Set([
                          e.category,
                          "Exam",
                          "Deadline",
                          "Workshop",
                          "Seminar",
                          "Assignment",
                          "Event",
                        ]),
                      ].map((t) => (
                        <option key={t}>{t}</option>
                      ))}
                    </select>
                  </label>
                </ActionForm>
              </details>
            )}
            <p>
              {[e.college, e.department, e.class_assignment]
                .filter(Boolean)
                .join(" / ")}
            </p>
          </article>
        ))}
    </>
  );
}
