import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { one } from "@/components/site";
import { Field, Page, primary } from "@/components/ui";
import { GAME } from "@/lib/auth";
import { currentUser, nameOf } from "@/lib/players";
import { Approve } from "./approve";

export const metadata: Metadata = { title: "Sign in your game", robots: { index: false } };

export default async function Device({ searchParams }: { searchParams: Promise<{ user_code?: string | string[] }> }) {
  const typed = one((await searchParams).user_code).replace(/[^a-z0-9]/gi, "").toUpperCase();
  const code = /^[A-Z0-9]{8}$/.test(typed) ? typed : "";
  const user = await currentUser();
  if (!user) redirect(`/login?next=${encodeURIComponent(code ? `/device?user_code=${code}` : "/device")}`);
  return (
    <Page title="Sign in your game" narrow>
      {code ? (
        <Approve key={code} code={code} game={GAME} name={nameOf(user)} />
      ) : (
        <form action="/device" className="space-y-4">
          {typed && <p role="alert" className="border-l-4 border-accent bg-panel px-3 py-2">A code has 8 letters and digits.</p>}
          <Field label="Code shown in your game" name="user_code" autoComplete="off" autoCapitalize="characters" spellCheck={false} required maxLength={12} placeholder="ABCD-EFGH" />
          <button className={`${primary} w-full`}>Continue</button>
        </form>
      )}
    </Page>
  );
}
