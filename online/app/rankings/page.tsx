import type { Metadata } from "next";
import Link from "next/link";
import { connection } from "next/server";
import { CAR_NAMES, one } from "@/components/site";
import { Face, link, Page } from "@/components/ui";
import { BOARDS, formatValue, isBoard, type Board } from "@/lib/game";
import { currentUser, nameOf, rankOf, ranking } from "@/lib/players";

export const metadata: Metadata = { title: "Rankings" };

export default async function Rankings({ searchParams }: { searchParams: Promise<{ board?: string | string[] }> }) {
  await connection();
  const asked = one((await searchParams).board), board: Board = isBoard(asked) ? asked : "race.ring";
  const user = await currentUser(), me = user ? nameOf(user).toLowerCase() : "";
  const places = ranking(board), own = user ? rankOf(user.id, board) : null;
  const listed = places.some((p) => p.name.toLowerCase() === me), timed = board !== "xp";
  return (
    <Page title="Rankings">
      <nav aria-label="Ranking" className="mb-6 flex flex-wrap gap-x-1 gap-y-2 border-b border-white/15">
        {(Object.keys(BOARDS) as Board[]).map((b) => (
          <Link key={b} href={`/rankings?board=${b}`} aria-current={b === board ? "page" : undefined} className={`heading min-h-11 border-b-4 px-3 py-2 text-lg ${b === board ? "border-accent" : "border-transparent text-dim hover:text-white"}`}>
            {BOARDS[b].name}
          </Link>
        ))}
      </nav>
      <p className="mb-4 text-dim">{BOARDS[board].about}.</p>
      {places.length === 0 ? (
        <p>Nobody is in this ranking yet. The first result takes first place.</p>
      ) : (
        <div className="relative overflow-x-auto" role="region" aria-label={`${BOARDS[board].name} ranking`} tabIndex={0}>
          <table className="w-full text-left whitespace-nowrap">
            <caption className="sr-only">{BOARDS[board].name}: the best {places.length}</caption>
            <thead className="border-b border-white/25 text-sm text-dim">
              <tr>
                {["Rank", "Player", "Level", board === "score" ? "Points" : timed ? "Time" : "Experience", ...(timed ? ["Car", "Date"] : [])].map((h) => (
                  <th key={h} scope="col" className="px-2 py-2 font-semibold sm:px-3">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {places.map((p) => (
                <tr key={p.name} className={`border-b border-white/10 ${p.name.toLowerCase() === me ? "bg-accent/20" : ""}`}>
                  <td className="heading px-2 py-2 text-lg sm:px-3">{p.rank}</td>
                  <th scope="row" className="px-2 py-2 sm:px-3 font-normal">
                    <span className="mr-3 inline-block w-8 align-middle"><Face picture={p.picture} className="h-8 w-8" /></span>
                    <Link className={link} href={`/players/${p.name}`}>{p.name}</Link>
                    {p.name.toLowerCase() === me && <span className="ml-2 text-sm text-dim">(you)</span>}
                  </th>
                  <td className="px-2 py-2 sm:px-3 text-amber">{p.level}</td>
                  <td className="px-2 py-2 sm:px-3 tabular-nums">{formatValue(board, p.value)}</td>
                  {timed && (
                    <>
                      <td className="px-2 py-2 sm:px-3">{p.car === null ? "" : CAR_NAMES[p.car]}</td>
                      <td className="px-2 py-2 sm:px-3 text-dim">{p.at === null ? "" : new Date(p.at).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" })}</td>
                    </>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {own !== null && !listed && <p className="mt-4">Your place: <strong>{own}</strong></p>}
    </Page>
  );
}
