import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { LoginForm } from "@/components/auth-forms";
import { one, safeNext } from "@/components/site";
import { Page } from "@/components/ui";
import { currentUser } from "@/lib/players";

export const metadata: Metadata = { title: "Sign in" };

export default async function Login({ searchParams }: { searchParams: Promise<{ next?: string | string[] }> }) {
  const next = safeNext(one((await searchParams).next));
  if (await currentUser()) redirect(next);
  return (
    <Page title="Sign in" narrow>
      <LoginForm next={next} />
    </Page>
  );
}
