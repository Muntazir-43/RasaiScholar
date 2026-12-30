import type { Metadata } from "next";
import { GeistSans } from "geist/font/sans";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: "RasaiScholar — Find your research supervisor", template: "%s · RasaiScholar" },
  description: "Explore research supervisors and scholarship routes for MS and PhD study in China, South Korea and Japan.",
  icons: { icon: "/brand/icon.webp" },
};

const initializeTheme = `(() => {
  let choice;
  try { choice = localStorage.getItem('rasaischolar-theme'); } catch {}
  document.documentElement.dataset.theme = choice === 'dark' || choice === 'light'
    ? choice : (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
})();`;

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={GeistSans.variable} suppressHydrationWarning>
      <head><script dangerouslySetInnerHTML={{ __html: initializeTheme }} /></head>
      <body>
        <a href="#main-content" className="skip-link">Skip to content</a>
        {children}
      </body>
    </html>
  );
}
