export const site = {
  name: "VeriCampus",
  tagline: "Answers from your college documents. Every claim cited.",
};
export const homes = {
  student: "/chat",
  faculty: "/faculty",
  hod: "/faculty",
  class_coordinator: "/coordinator",
  admin: "/admin",
};
export const shared = [
  "/chat",
  "/history",
  "/calendar",
  "/notifications",
  "/profile",
];
export const admin = [
  "/admin",
  ...[
    "users",
    "documents",
    "notices",
    "queries",
    "feedback",
    "analytics",
    "evaluation",
    "settings",
  ].map((s) => "/admin/" + s),
];
export function permitted(path, role) {
  if (!homes[role]) return false;
  if (shared.includes(path) || /^\/chat\/[a-f0-9-]{36}$/.test(path))
    return true;
  if (admin.includes(path)) return role === "admin";
  if (path === "/faculty") return ["admin", "faculty", "hod"].includes(role);
  return (
    (["/coordinator", "/coordinator/notices/new"].includes(path) ||
      /^\/coordinator\/notices\/\d+$/.test(path)) &&
    ["class_coordinator", "admin"].includes(role)
  );
}
export function destination(user, next) {
  if (user.must_change_password) return "/change-password";
  return permitted(next, user.role) ? next : homes[user.role];
}
