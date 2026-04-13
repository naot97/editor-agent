import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "editor-agent",
  description: "Chat-driven video editor",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
