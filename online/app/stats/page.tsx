import type { Metadata } from "next";
import { notFound } from "next/navigation";
import type { ReactNode } from "react";
import { CAR_NAMES } from "@/components/site";
import { Page, Stat } from "@/components/ui";
import { currentUser } from "@/lib/players";
import { isOwner, statistics, type Count } from "@/lib/stats";

export const metadata: Metadata = { title: "Statistics", robots: { index: false } };

const n = (v: number) => v.toLocaleString("en"), hours = (minutes: number) => (minutes / 60).toLocaleString("en", { maximumFractionDigits: 1 });
const NAMES: Record<string, string> = {
  mac: "Mac", windows: "Windows", circuit: "Race: Neon Circuit", ring: "Race: Shuto Ring", roam: "Free roam", attack: "Traffic attack", online: "Joined others online",
  slow: "Below 30 frames a second", fair: "30 to 55", smooth: "Above 55", low: "Low", medium: "Medium", high: "High", ultra: "Ultra",
};
const nameOf = (key: string) => (/^car\d$/.test(key) ? CAR_NAMES[Number(key.slice(3))] : NAMES[key]) ?? key;

const Part = ({ title, about, children }: { title: string; about?: string; children: ReactNode }) => (
  <section className="space-y-3">
    <h2 className="heading text-2xl">{title}</h2>
    {about && <p className="text-dim">{about}</p>}
    {children}
  </section>
);
function Shares({ title, about, rows }: { title: string; about: string; rows: Count[] }) {
  const all = rows.reduce((sum, r) => sum + r.value, 0);
  return (
    <Part title={title} about={about}>
      {all === 0 ? (
        <p>Nothing yet.</p>
      ) : (
        <ul className="space-y-3">
          {rows.map((r) => (
            <li key={r.name}>
              <p className="flex justify-between gap-3"><span>{nameOf(r.name)}</span><span className="tabular-nums">{n(r.value)} <span className="text-dim">({Math.round((r.value / all) * 100)}%)</span></span></p>
              <progress className="level mt-1 block h-2 w-full" value={r.value} max={all} aria-label={nameOf(r.name)} />
            </li>
          ))}
        </ul>
      )}
    </Part>
  );
}

export default async function Statistics() {
  if (!isOwner(await currentUser())) notFound(); // to everybody else the page does not exist
  const s = statistics();
  return (
    <Page title="Statistics">
      <div className="space-y-12">
        <dl className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <Stat label="Downloads" value={n(s.downloads)} />
          <Stat label="Players who opened it" value={n(s.players.ever)} />
          <Stat label="Times opened" value={n(s.opens)} />
          <Stat label="Hours driven" value={hours(s.minutes)} />
          <Stat label="Players today" value={n(s.players.today)} />
          <Stat label="Players this week" value={n(s.players.week)} />
          <Stat label="Players this month" value={n(s.players.month)} />
          <Stat label="Accounts" value={n(s.accounts)} />
        </dl>
        <Part title="Last 30 days" about="Days are in UTC. Downloads per day are known from the second day on.">
          <div className="relative overflow-x-auto" role="region" aria-label="Last 30 days" tabIndex={0}>
            <table className="w-full text-left whitespace-nowrap">
              <thead className="border-b border-white/25 text-sm text-dim">
                <tr>{["Day", "Downloads", "Players", "New", "Opened", "Hours driven"].map((h) => <th key={h} scope="col" className="px-2 py-2 font-semibold sm:px-3">{h}</th>)}</tr>
              </thead>
              <tbody className="tabular-nums">
                {s.days.map((d) => (
                  <tr key={d.day} className="border-b border-white/10">
                    <th scope="row" className="px-2 py-2 font-normal sm:px-3">{d.day}</th>
                    {[d.downloads === null ? "–" : n(d.downloads), n(d.players), n(d.fresh), n(d.opens), hours(d.minutes)].map((v, i) => <td key={i} className="px-2 py-2 sm:px-3">{v}</td>)}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Part>
        <div className="grid gap-12 md:grid-cols-2">
          <Shares title="Modes" about={`Times started, last 30 days. Races finished: ${n(s.recent(["finished"])[0]?.value ?? 0)}.`} rows={s.recent(["circuit", "ring", "roam", "attack", "online"])} />
          <Shares title="Smoothness" about="Minutes driven, last 30 days." rows={s.recent(["slow", "fair", "smooth"])} />
          <Shares title="Graphics" about="Minutes driven, last 30 days." rows={s.recent(["low", "medium", "high", "ultra"])} />
          <Shares title="Cars" about="Minutes driven, last 30 days." rows={s.recent(CAR_NAMES.map((_, i) => `car${i}`)).filter((c) => c.value > 0).sort((a, b) => b.value - a.value)} />
          <Shares title="Systems" about="Times opened, last 30 days." rows={s.systems} />
          <Shares title="Versions" about="Times opened, last 30 days." rows={s.versions} />
        </div>
        <Part title="Downloads by file" about="Counted by GitHub. Somebody who downloads twice counts twice, and so do robots.">
          <ul className="divide-y divide-white/15 border-y border-white/15">
            {s.files.map((f) => <li key={f.release + f.file} className="flex justify-between gap-3 py-2"><span className="min-w-0 break-words">{f.release}: {f.file}</span><span className="tabular-nums">{n(f.total)}</span></li>)}
          </ul>
        </Part>
        <Part title="What the numbers mean">
          <p className="max-w-prose text-dim">Only versions with this feature are counted, and only while a player has it switched on and the game can reach the server. A second computer, or a deleted settings folder, counts as another player. {n(s.unclean)} of {n(s.opens)} starts followed a game that did not close normally: a crash, a forced quit or a computer that was switched off.</p>
        </Part>
      </div>
    </Page>
  );
}
