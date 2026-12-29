import { bodyOf, text } from "@/lib/gameApi";
import { record } from "@/lib/stats";
import { parseTally } from "@/lib/tally";

// Without an account. The address only limits how often one place may send; it stays in memory for an hour at most and is never stored with the numbers.
const calls = new Map<string, number>();
setInterval(() => calls.clear(), 3600e3).unref();

export async function POST(request: Request) {
  if (request.headers.has("origin")) return text("error not from a website", 403);
  const from = request.headers.get("x-real-ip") ?? "", n = (calls.get(from) ?? 0) + 1;
  if (n > 60 || calls.size > 50_000) return text("error too many requests", 429);
  calls.set(from, n);
  const t = parseTally((await bodyOf(request, 2048)) ?? "");
  if (!t) return text("error bad statistics", 400);
  record(t);
  return text("ok");
}
