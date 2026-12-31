import { notFound } from "next/navigation";
import Auth from "../../components/Auth";
import Workspace from "../../components/Workspace";
import { permitted } from "../../lib/site";
export default async function Page({ params }) {
  const path = (await params).path.join("/");
  if (
    [
      "login",
      "register",
      "forgot-password",
      "reset-password",
      "change-password",
    ].includes(path)
  )
    return <Auth mode={path} />;
  if (!permitted("/" + path, "admin")) notFound();
  return <Workspace key={path} path={path} />;
}
