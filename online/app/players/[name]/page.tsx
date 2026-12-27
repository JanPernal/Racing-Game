import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { connection } from "next/server";
import { cache } from "react";
import { USERNAME } from "@/components/site";
import { Level, Page, Stat } from "@/components/ui";
import { formatTime, GOALS, MAP } from "@/lib/game";
import { publicPlayer } from "@/lib/players";
import { namedRoads, pieces, sum } from "@/lib/profile";

type Props = { params: Promise<{ name: string }> };

const player = cache(publicPlayer); // the title and the page ask for the same one
async function find(params: Props["params"]) {
  await connection();
  const { name } = await params;
  return (USERNAME.test(name) && player(name)) || notFound();
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  return { title: (await find(params)).name };
}

export default async function Player({ params }: Props) {
  const { name, since, profile } = await find(params);
  const total = (k: string) => sum(profile, k).toLocaleString("en");
  const time = (k: string) => {
    const v = profile.low.get(k);
    return v === undefined ? "No time yet" : formatTime(v);
  };
  const top = profile.high.get("top"), score = profile.high.get("score");
  const percent = Math.min(100, (100 * pieces(profile)) / MAP.pieces);
  return (
    <Page title={name}>
      <p className="-mt-4 mb-6 text-dim">Driving since {since.toLocaleDateString("en-GB", { month: "long", year: "numeric" })}</p>
      <div className="max-w-md">
        <Level xp={sum(profile, "xp")} />
      </div>
      <h2 className="heading mt-10 mb-3 text-2xl">On the road</h2>
      <dl className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <Stat label="Kilometres" value={Math.floor(sum(profile, "metres") / 1000).toLocaleString("en")} />
        <Stat label="Named roads found" value={`${Math.min(namedRoads(profile), MAP.named)} of ${MAP.named}`} />
        <Stat label="Map driven" value={`${percent.toFixed(1)} %`} />
        <Stat label="Top speed" value={top === undefined ? "None yet" : `${Math.round(top)} km/h`} />
        <Stat label="Overtakes" value={total("passes")} />
        <Stat label="Close overtakes" value={total("close")} />
        <Stat label="Crashes" value={total("crashes")} />
        <Stat label="Races" value={total("races")} />
        <Stat label="Wins" value={total("wins")} />
        <Stat label="Online drives" value={total("online")} />
        <Stat label="Online wins" value={total("onlinewins")} />
        <Stat label="Traffic attack best" value={score === undefined ? "None yet" : Math.round(score).toLocaleString("en")} />
      </dl>
      <h2 className="heading mt-10 mb-3 text-2xl">Best times</h2>
      <dl className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <Stat label="Shuto Ring race" value={time("race.ring")} />
        <Stat label="Neon Circuit race" value={time("race.circuit")} />
        <Stat label="Shuto Ring lap" value={time("lap.ring")} />
        <Stat label="Neon Circuit lap" value={time("lap.circuit")} />
      </dl>
      <h2 className="heading mt-10 mb-3 text-2xl">Achievements: {GOALS.filter((g) => profile.done.has(g.key)).length} of {GOALS.length}</h2>
      <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {GOALS.map((g) => {
          const earned = profile.done.has(g.key);
          return (
            <li key={g.key} className={`border p-3 ${earned ? "border-amber bg-panel" : "border-white/15"}`}>
              <h3 className={`heading text-lg ${earned ? "" : "text-dim"}`}>{g.name}</h3>
              <p className="text-sm text-dim">{g.how}</p>
              <p className="mt-1 text-sm">
                <span className="text-amber">{g.xp.toLocaleString("en")} XP</span>
                <span className="text-dim">, {earned ? "earned" : "not earned yet"}</span>
              </p>
            </li>
          );
        })}
      </ul>
    </Page>
  );
}
