"use server";
import { APIError } from "better-auth/api";
import { headers } from "next/headers";
import { redirect } from "next/navigation";
import { auth } from "@/lib/auth";
import { currentUser } from "@/lib/players";

export type Result = { message: string };

/** Every action starts here: a server action can be called by anybody who knows its number. */
async function signedIn() {
  if (!(await currentUser())) redirect("/login?next=/account");
  return headers();
}
function failed(error: unknown): Result {
  if (!(error instanceof APIError)) throw error;
  return { message: error.body?.message ?? "That did not work." };
}
const tries = new Map<string, { n: number; until: number }>(); // Better Auth counts only what comes in through /api/auth
async function mayTry(): Promise<boolean> {
  const id = (await currentUser())?.id ?? "", now = Date.now(), t = tries.get(id);
  if (t && t.until > now) return ++t.n <= 5;
  if (tries.size > 10_000) tries.clear();
  tries.set(id, { n: 1, until: now + 60_000 });
  return true;
}
const TOO_MANY: Result = { message: "Too many attempts. Wait a minute and try again." };
const field = (data: FormData, name: string) => String(data.get(name) ?? "");

export async function changePassword(_: Result | null, data: FormData): Promise<Result> {
  const h = await signedIn();
  if (!(await mayTry())) return TOO_MANY;
  try {
    await auth.api.changePassword({ headers: h, body: { currentPassword: field(data, "current"), newPassword: field(data, "new"), revokeOtherSessions: true } });
  } catch (error) {
    return failed(error);
  }
  redirect("/account?changed=1"); // a new page: the sign-in is a new one now and the old cookie no longer counts
}

export async function signOutSession(data: FormData): Promise<void> {
  const h = await signedIn();
  // The page only knows the number of a session, never the secret that stands for it.
  const session = (await auth.api.listSessions({ headers: h })).find((s) => s.id === field(data, "id"));
  if (session) await auth.api.revokeSession({ headers: h, body: { token: session.token } });
  redirect("/account");
}

export async function signOutEverywhere(): Promise<void> {
  const h = await signedIn();
  await auth.api.revokeSessions({ headers: h });
  await auth.api.signOut({ headers: h }); // removes the cookie of this browser as well
  redirect("/login");
}

export async function signOut(data: FormData): Promise<void> {
  const h = await signedIn();
  await auth.api.signOut({ headers: h });
  redirect(field(data, "to") === "login" ? "/login?next=/account" : "/");
}

export async function deleteAccount(_: Result | null, data: FormData): Promise<Result> {
  const h = await signedIn(), password = field(data, "password");
  if (field(data, "confirm").trim() !== "DELETE" || !password) return { message: "Enter your password and type DELETE." };
  if (!(await mayTry())) return TOO_MANY;
  try {
    await auth.api.deleteUser({ headers: h, body: { password } });
  } catch (error) {
    return failed(error);
  }
  redirect("/?deleted=1");
}
