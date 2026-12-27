import { asPlayer, bodyOf, text } from "@/lib/gameApi";
import { isBoard } from "@/lib/game";
import { startRun } from "@/lib/players";

export const POST = (request: Request) =>
  asPlayer(request, async (u) => {
    const board = (await bodyOf(request, 100))?.trim() ?? "";
    return isBoard(board) && board !== "xp" ? text(`run ${startRun(u.id, board)}`) : text("error unknown ranking", 400);
  });
