import type { Metadata } from "next";
import Link from "next/link";
import { Page, primary } from "@/components/ui";

export const metadata: Metadata = { title: "Not found" };

export default function NotFound() {
  return (
    <Page title="Wrong turn" narrow>
      <p className="mb-6 text-dim">This page or player does not exist.</p>
      <Link className={primary} href="/">Back to the start</Link>
    </Page>
  );
}
