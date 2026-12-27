import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { SignUpForm } from "@/components/auth-forms";
import { one, safeNext } from "@/components/site";
import { Page } from "@/components/ui";
import { currentUser } from "@/lib/players";

export const metadata: Metadata = { title: "Create account" };

export default async function SignUp({ searchParams }: { searchParams: Promise<{ next?: string | string[] }> }) {
  const next = safeNext(one((await searchParams).next));
  if (await currentUser()) redirect(next);
  return (
    <Page title="Create account" narrow>
      <SignUpForm next={next} />
    </Page>
  );
}
