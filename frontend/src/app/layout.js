import Install from "../components/Install";
import "./globals.css";
import { site } from "../lib/site";
export const metadata = {
  title: site.name,
  description: site.tagline,
  manifest: "/manifest.webmanifest",
  icons: { icon: "/campus.svg" },
};
export default function Layout({ children }) {
  return (
    <html lang="en">
      <body>
        <Install />
        {children}
      </body>
    </html>
  );
}
