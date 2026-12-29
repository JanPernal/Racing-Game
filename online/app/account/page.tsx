import { APIError } from "better-auth/api";
import type { Metadata } from "next";
import { headers } from "next/headers";
import Link from "next/link";
import { redirect } from "next/navigation";
import { one } from "@/components/site";
import { Badges, Level, link, Page, secondary, Stat } from "@/components/ui";
import { auth } from "@/lib/auth";
import { currentUser, nameOf, profileOf, worn } from "@/lib/players";
import { sum } from "@/lib/profile";
import { isOwner } from "@/lib/stats";
import { signOut, signOutEverywhere, signOutSession } from "./actions";
import { DeleteForm, PasswordForm } from "./forms";

export const metadata: Metadata = { title: "Account", robots: { index: false } };

/** Better Auth shows the list only to a sign-in of the last day; null means this one is older. */
async function sessions() {
  const h = await headers();
  try {
    const current = (await auth.api.getSession({ headers: h }))?.session.id;
    return (await auth.api.listSessions({ headers: h })).map(({ id, userAgent, ipAddress, createdAt }) => ({ id, userAgent, ipAddress, createdAt, current: id === current }));
  } catch (error) {
    if (error instanceof APIError && error.body?.code === "SESSION_NOT_FRESH") return null;
    throw error;
  }
}

function device(agent: string | null | undefined) {
  const browser = [["Edg/", "Edge"], ["Firefox/", "Firefox"], ["Chrome/", "Chrome"], ["Safari/", "Safari"]].find(([mark = ""]) => agent?.includes(mark))?.[1];
  const system = ["Windows", "iPhone", "iPad", "Android", "Mac OS", "Linux"].find((s) => agent?.includes(s));
  if (browser) return system ? `${browser} on ${system === "Mac OS" ? "Mac" : system}` : browser;
  return agent ? `Game or other program (${agent.slice(0, 60)})` : "Game or other program";
}

const day = (d: Date) => d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });

export default async function Account({ searchParams }: { searchParams: Promise<{ changed?: string | string[] }> }) {
  const user = await currentUser();
  if (!user) redirect("/login?next=/account");
  const name = nameOf(user), profile = profileOf(user.id), list = await sessions(), changed = one((await searchParams).changed) === "1";
  return (
    <Page title="Account">
      <div className="space-y-12">
        <section aria-labelledby="you" className="space-y-4">
          <h2 id="you" className="heading text-2xl break-words">{name}</h2>
          <Badges {...worn(profile)} />
          <p className="text-dim">Change your picture and banner in the game, under PROFILE.</p>
          <div className="max-w-md">
            <Level xp={sum(profile, "xp")} />
          </div>
          <dl className="grid max-w-md grid-cols-3 gap-4">
            <Stat label="Kilometres" value={Math.floor(sum(profile, "metres") / 1000).toLocaleString("en")} />
            <Stat label="Races" value={sum(profile, "races").toLocaleString("en")} />
            <Stat label="Wins" value={sum(profile, "wins").toLocaleString("en")} />
          </dl>
          <p>
            <Link className={link} href={`/players/${name}`}>Your public profile</Link>
          </p>
          {isOwner(user) && (
            <p>
              <Link className={link} href="/stats">Statistics of the game</Link>
            </p>
          )}
        </section>

        <section aria-labelledby="signed-in" className="space-y-4">
          <h2 id="signed-in" className="heading text-2xl">Signed in</h2>
          {list ? (
            <ul className="divide-y divide-white/15 border-y border-white/15">
              {list.map((s) => (
                <li key={s.id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                  <div className="min-w-0">
                    <p className="break-words">{device(s.userAgent)}{s.current && <strong> (this browser)</strong>}</p>
                    <p className="text-sm break-all text-dim">Since {day(s.createdAt)}{s.ipAddress ? `, from ${s.ipAddress}` : ""}</p>
                  </div>
                  {!s.current && (
                    <form action={signOutSession}>
                      <input type="hidden" name="id" value={s.id} />
                      <button className={secondary}>Sign out</button>
                    </form>
                  )}
                </li>
              ))}
            </ul>
          ) : (
            <form action={signOut} className="space-y-3">
              <input type="hidden" name="to" value="login" />
              <p className="text-dim">To see the list, sign in again. This protects it if somebody else gets hold of an old sign-in.</p>
              <button className={secondary}>Sign in again</button>
            </form>
          )}
          <div className="flex flex-wrap gap-3">
            <form action={signOut}>
              <button className={secondary}>Sign out this browser</button>
            </form>
            <form action={signOutEverywhere}>
              <button className={secondary}>Sign out everywhere</button>
            </form>
          </div>
        </section>

        <section aria-labelledby="password" className="space-y-4">
          <h2 id="password" className="heading text-2xl">Password</h2>
          <PasswordForm changed={changed} />
        </section>

        <section aria-labelledby="delete" className="space-y-4">
          <h2 id="delete" className="heading text-2xl">Delete account</h2>
          <p className="max-w-prose text-dim">This deletes your account, your profile and your results at once, and cannot be undone. Backup copies of the database still hold them until newer copies replace them, see the <Link className={link} href="/privacy">privacy page</Link>.</p>
          <DeleteForm />
        </section>
      </div>
    </Page>
  );
}
