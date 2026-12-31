import { site } from "../lib/site";
export default function Brand() {
  return (
    <a className="brand" href="/">
      <img width="34" height="34" src="/campus.svg" alt="" />
      {site.name}
    </a>
  );
}
