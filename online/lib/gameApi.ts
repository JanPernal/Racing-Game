import "server-only";
import type { User } from "./auth";
import { currentUser, nameOf } from "./players";

// The game speaks plain text, one fact per line, so that it needs no library to read it.
export const text = (body: string, status = 200) => new Response(body + "\n", { status, headers: { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" } });

const calls = new Map<string, { n: number; until: number }>(); // per player and minute; one process, so memory is enough
export async function asPlayer(request: Request, work: (u: User, name: string) => Response | Promise<Response>): Promise<Response> {
  if (request.method !== "GET" && request.headers.has("origin")) return text("error not from a website", 403); // only the game calls these, never a page in a browser
  const user = await currentUser();
  if (!user) return text("error sign in", 401);
  const now = Date.now(), c = calls.get(user.id);
  if (!c || c.until < now) {
    if (calls.size > 10_000) calls.clear();
    calls.set(user.id, { n: 1, until: now + 60_000 });
  } else if (++c.n > 120) return text("error too many requests", 429);
  return work(user, nameOf(user));
}

/** The body as text, but never more than `most` bytes of it. */
export async function bodyOf(request: Request, most: number): Promise<string | null> {
  const reader = request.body?.getReader();
  if (!reader) return "";
  const parts: Uint8Array[] = [];
  let size = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    size += value.byteLength;
    if (size > most) {
      await reader.cancel();
      return null;
    }
    parts.push(value);
  }
  return Buffer.concat(parts).toString("utf8");
}
