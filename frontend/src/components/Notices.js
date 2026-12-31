import { ActionForm } from "./Management";
export default function Notices({ items, user, reload }) {
  return items.map((n) => (
    <article key={n.id} className="row">
      <small>
        {n.read ? "Read" : "Unread"} · {n.class_assignment} ·{" "}
        {new Date(n.created_at).toLocaleDateString()}
      </small>
      <h3>
        {["admin", "class_coordinator"].includes(user.role) ? (
          <a href={"/coordinator/notices/" + n.id}>{n.title}</a>
        ) : (
          n.title
        )}
      </h3>
      <p className="preserve">{n.body}</p>
      {!n.read && (
        <ActionForm
          path={"workspace/notices/" + n.id + "/read"}
          onDone={reload}
          label="Mark read"
        />
      )}
      {(user.role === "admin" ||
        (user.role === "class_coordinator" && user.id === n.created_by)) && (
        <details>
          <summary>Manage notice</summary>
          <ActionForm
            path={"workspace/notices/" + n.id}
            method="PATCH"
            onDone={reload}
            label="Save notice"
          >
            <label>
              Title
              <input
                required
                minLength={2}
                name="title"
                defaultValue={n.title}
              />
            </label>
            <label>
              Message
              <textarea required name="body" defaultValue={n.body} />
            </label>
          </ActionForm>
          <ActionForm
            path={"workspace/notices/" + n.id + "/resend"}
            label="Resend device alert"
          />
          <ActionForm
            path={"workspace/notices/" + n.id}
            method="DELETE"
            onDone={reload}
            label="Delete notice"
          >
            <label className="check">
              <input required type="checkbox" />
              Confirm removal from class notices and search
            </label>
            <input name="unused" type="hidden" />
          </ActionForm>
        </details>
      )}
    </article>
  ));
}
