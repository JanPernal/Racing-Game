import type { NextRequest } from "next/server";
import { asPlayer, text } from "@/lib/gameApi";
import { isBoard } from "@/lib/game";
import { rankOf, ranking } from "@/lib/players";

export const GET = (request: NextRequest) =>
  asPlayer(request, (u) => {
    const board = request.nextUrl.searchParams.get("board") ?? "";
    if (!isBoard(board)) return text("error unknown ranking", 400);
    return text([`own ${rankOf(u.id, board) ?? 0}`, ...ranking(board, 20).map((p) => `place ${p.rank} ${p.name} ${p.level} ${p.value} ${p.car ?? -1} ${p.picture}`)].join("\n"));
  });
