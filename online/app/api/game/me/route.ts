import { asPlayer, text } from "@/lib/gameApi";
import { PROTOCOL } from "@/lib/game";
import { levelOfPlayer } from "@/lib/players";

export const GET = (request: Request) => asPlayer(request, (u, name) => text(`me ${u.id} ${name} ${levelOfPlayer(u.id)} ${PROTOCOL}`));
