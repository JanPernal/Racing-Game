import { toNextJsHandler } from "better-auth/next-js";
import { auth } from "@/lib/auth";
import { bodyOf, text } from "@/lib/gameApi";

const handler = toNextJsHandler(auth);
// Only what the website and the game use can be reached from outside. Changing a password and deleting an account go through
// app/account/actions.ts, which always asks for the password.
const OPEN = /^\/api\/auth\/(get-session|sign-up\/email|sign-in\/(email|username)|sign-out|request-password-reset|reset-password(\/[\w-]+)?|device(\/(code|token|approve|deny))?|error)$/;
const open = (request: Request) => OPEN.test(new URL(request.url).pathname);

export const GET = (request: Request) => (open(request) ? handler.GET(request) : text("not found", 404));
export async function POST(request: Request) {
  if (!open(request)) return text("not found", 404);
  const body = await bodyOf(request, 8 * 1024); // a password and a name need less
  return body === null ? text("too much", 413) : handler.POST(new Request(request.url, { method: "POST", headers: request.headers, body }));
}
