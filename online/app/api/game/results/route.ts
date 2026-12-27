import { asPlayer, bodyOf, text } from "@/lib/gameApi";
import { finishRun } from "@/lib/players";

export const POST = (request: Request) =>
  asPlayer(request, async (u) => {
    const [run, value, car, cars] = ((await bodyOf(request, 200)) ?? "").trim().split(" ");
    const r = finishRun(u.id, run ?? "", Number(value), Number(car), Number(cars ?? 0));
    return r.ok ? text(`rank ${r.rank} ${r.best ? 1 : 0}`) : text(`error ${r.why}`, 422);
  });
