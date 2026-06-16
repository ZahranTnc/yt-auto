import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "YTAuto — YouTube Video Generator",
  description: "Generate long-form YouTube videos automatically",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
