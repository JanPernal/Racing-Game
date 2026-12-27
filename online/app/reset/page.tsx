import type { Metadata } from "next";
import Link from "next/link";
import { ResetForm } from "@/components/auth-forms";
import { one } from "@/components/site";
import { Alert, Page, primary } from "@/components/ui";

export const metadata: Metadata = { title: "Choose a new password", robots: { index: false } };

export default async function Reset({ searchParams }: { searchParams: Promise<{ token?: string | string[]; error?: string | string[] }> }) {
  const query = await searchParams, token = one(query.token);
  return (
    <Page title="New password" narrow>
      {token && !query.error ? (
        <ResetForm token={token} />
      ) : (
        <div className="space-y-4">
          <Alert>This link is not valid any more. Links work once, for one hour.</Alert>
          <Link className={primary} href="/forgot">Send a new link</Link>
        </div>
      )}
    </Page>
  );
}
