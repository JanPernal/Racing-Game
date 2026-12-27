import type { Metadata, Viewport } from "next";
import Link from "next/link";
import { connection } from "next/server";
import type { ReactNode } from "react";
import { REPO } from "@/components/site";
import { currentUser, nameOf } from "@/lib/players";
import "./globals.css";

const about = "Free open-world street racing in Japan, for Windows and Mac.";

export async function generateMetadata(): Promise<Metadata> {
  await connection(); // the address of the site is only known when the server runs
  return {
    metadataBase: new URL(process.env.BETTER_AUTH_URL ?? "http://localhost:3000"),
    title: { default: "Neon Shuto", template: "%s | Neon Shuto" },
    description: about,
    openGraph: { siteName: "Neon Shuto", type: "website", title: "Neon Shuto", description: about, images: [{ url: "/social.jpg", width: 1280, height: 640 }] },
    twitter: { card: "summary_large_image" },
  };
}
export const viewport: Viewport = { themeColor: "#07090d", colorScheme: "dark" };

const item = "inline-flex min-h-11 items-center px-1.5 text-dim hover:text-white sm:px-3";

export default async function Layout({ children }: { children: ReactNode }) {
  const user = await currentUser();
  return (
    <html lang="en">
      <body className="flex min-h-dvh flex-col">
        <a href="#content" className="sr-only focus:not-sr-only focus:absolute focus:z-10 focus:bg-white focus:px-3 focus:py-2 focus:text-bg">Skip to content</a>
        <header className="border-b border-white/10">
          <nav aria-label="Main" className="mx-auto flex max-w-5xl flex-wrap items-center gap-x-1 px-4 py-2 text-sm sm:gap-x-2 sm:px-6 sm:text-base">
            <Link href="/" className="heading mr-auto inline-flex min-h-11 items-center text-xl whitespace-nowrap sm:text-2xl">
              Neon<span className="ml-1.5 text-accent">Shuto</span>
            </Link>
            <Link className={item} href="/rankings">Rankings</Link>
            {user ? (
              <Link className={item} href="/account">
                <span className="max-w-24 truncate sm:max-w-40">{nameOf(user)}</span>
              </Link>
            ) : (
              <>
                <Link className={item} href="/login">Sign in</Link>
                <Link className={item} href="/signup">Sign up</Link>
              </>
            )}
          </nav>
        </header>
        <main id="content" className="flex-1">{children}</main>
        <footer className="border-t border-white/10">
          <div className="mx-auto flex max-w-5xl flex-wrap gap-x-4 px-4 py-4 text-sm sm:px-6">
            <Link className={item} href="/privacy">Privacy</Link>
            <a className={item} href={REPO}>Source on GitHub</a>
            <a className={item} href={`${REPO}/discussions`}>Discussions</a>
          </div>
        </footer>
      </body>
    </html>
  );
}
