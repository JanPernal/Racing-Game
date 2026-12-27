"use client";
import { Page, primary } from "@/components/ui";

export default function Error({ retry }: { retry: () => void }) {
  return (
    <Page title="Something went wrong" narrow>
      <p className="mb-6 text-dim">The page could not be shown. Try again in a moment.</p>
      <button type="button" className={primary} onClick={() => retry()}>Try again</button>
    </Page>
  );
}
