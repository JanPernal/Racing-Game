import { asPlayer, bodyOf, text } from "@/lib/gameApi";
import { syncProfile } from "@/lib/players";
import { parse } from "@/lib/profile";

export const POST = (request: Request) =>
  asPlayer(request, async (u) => {
    const body = await bodyOf(request, 256 * 1024), p = body === null ? null : parse(body);
    if (!p) return text("error bad profile", 400);
    if (p.owner && p.owner !== u.id) return text("error another player's profile", 409);
    return text(syncProfile(u.id, p).trimEnd());
  });
