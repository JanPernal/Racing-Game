import "server-only";
import { randomUUID } from "node:crypto";
import { headers } from "next/headers";
import { cache } from "react";
import { auth, shown, type User } from "./auth";
import { db, transaction } from "./db";
import { BANNERS, BOARDS, CARS, levelOf, PICTURES, type Badge, type Board } from "./game";
import { empty, merge, parse, sum, write, type Profile } from "./profile";

// Everything the pages and the game may read or change. Each function that touches somebody's data takes the user from the session, never from the request.

export const currentUser = cache(async (): Promise<User | null> => (await auth.api.getSession({ headers: await headers() }))?.user ?? null);
export const nameOf = (u: User) => shown(u.username ?? "", u.displayUsername);

const str = (v: unknown) => (typeof v === "string" ? v : "");
const num = (v: unknown) => (typeof v === "number" ? v : 0);

export const levelOfPlayer = (userId: string) => levelOf(num(db.prepare("SELECT xp FROM profile WHERE user_id = ?").get(userId)?.xp)).level;
export function profileOf(userId: string): Profile {
  const row = db.prepare("SELECT text FROM profile WHERE user_id = ?").get(userId);
  return (row && parse(str(row.text))) || empty();
}

/** The number that src/badges.cpp keeps: seconds, two digits for the picture, two for the banner. What a player has not earned is not shown. */
function chosen(wear: number, level: number, done: (goal: string) => boolean): { picture: number; banner: number } {
  const own = (list: readonly Badge[], k: number) => {
    const b = list[k];
    return b && (b.goal ? done(b.goal) : level >= b.level) ? k : 0;
  };
  return { picture: own(PICTURES, Math.floor(wear / 100) % 100), banner: own(BANNERS, wear % 100) };
}
export const worn = (p: Profile) => chosen(Math.floor(p.high.get("wear") ?? 0), levelOf(sum(p, "xp")).level, (g) => p.done.has(g));
/** The same for a list of players, without reading all the roads in each profile. */
const pictureIn = (text: string, xp: number) => chosen(Number(/^high wear (\d{1,15})$/m.exec(text)?.[1] ?? 0), levelOf(xp).level, (g) => text.includes(`\ndone ${g}\n`)).picture;

// Experience grows with time spent driving. This is several times what a good driver gets, and enough at the start for weeks without an account. What does not fit comes with a later sync.
const XP_PER_SECOND = 15, XP_AT_MOST = 60_000;
/** Bests that no car in the game can reach are left out. */
function believable(p: Profile): Profile {
  for (const [k, v] of p.low) if (v < (k === "race.circuit" || k === "race.ring" ? FASTEST[k] : k.startsWith("lap.") ? 30 : 0)) p.low.delete(k);
  for (const [k, v] of p.high) if (v < 0 || (k === "top" && v > 600)) p.high.delete(k);
  return p;
}
export function syncProfile(userId: string, sent: Profile): string {
  return transaction(() => {
    const row = db.prepare("SELECT text, synced, room FROM profile WHERE user_id = ?").get(userId), now = Date.now();
    const p = (row && parse(str(row.text))) || empty();
    const room = merge(p, believable(sent), row ? Math.min(XP_AT_MOST, num(row.room) + (XP_PER_SECOND * (now - num(row.synced))) / 1000) : XP_AT_MOST);
    p.owner = userId;
    const text = write(p);
    db.prepare("INSERT INTO profile (user_id, text, xp, synced, room) VALUES (?, ?, ?, ?, ?) ON CONFLICT (user_id) DO UPDATE SET text = excluded.text, xp = excluded.xp, synced = excluded.synced, room = excluded.room").run(userId, text, sum(p, "xp"), now, room);
    return text;
  });
}

type Timed = Exclude<Board, "xp">;
/** The server notes when a drive began. A result has to fit the time that has really passed since. */
export function startRun(userId: string, board: Timed): string {
  const id = randomUUID();
  db.prepare("DELETE FROM run WHERE user_id = ? AND started < ?").run(userId, Date.now() - 6 * 3600e3);
  db.prepare("INSERT INTO run (id, user_id, board, started) VALUES (?, ?, ?, ?)").run(id, userId, board, Date.now());
  return id;
}
const FASTEST: Record<"race.circuit" | "race.ring", number> = { "race.circuit": 60, "race.ring": 120 }; // seconds that no car in the game can beat
/** The most that Overtaking in src/profile.cpp can give for so many cars and seconds: every car oncoming, fast and by a hair's breadth, and all the time in a wide, fast drift. */
function mostPoints(cars: number, seconds: number): number {
  const slid = 0.1 * seconds, mult = (passed: number) => Math.min(20, 1 + 0.4 * passed + slid), n = Math.min(cars, 48);
  let points = 360 * seconds * mult(cars);
  for (let i = 0; i < n; i++) points += 1350 * mult(i);
  return points + (cars - n) * 27_000;
}

export function finishRun(userId: string, id: string, value: number, car: number, cars: number): { ok: true; rank: number; best: boolean } | { ok: false; why: string } {
  if (!Number.isFinite(value) || value <= 0 || !Number.isInteger(car) || car < 0 || car >= CARS) return { ok: false, why: "bad result" };
  return transaction(() => {
    const run = db.prepare("DELETE FROM run WHERE id = ? AND user_id = ? RETURNING board, started").get(id, userId); // each run counts once
    if (!run) return { ok: false as const, why: "unknown run" };
    const board = str(run.board) as Timed, passed = (Date.now() - num(run.started)) / 1000;
    if (board === "score" ? !Number.isInteger(cars) || cars < 0 || value > mostPoints(cars, passed + 3) || cars > 3 + passed * 3 : value < FASTEST[board] || value > passed + 3) return { ok: false as const, why: "not possible" };
    const had = db.prepare("SELECT value FROM best WHERE user_id = ? AND board = ?").get(userId, board), lower = BOARDS[board].lower;
    const best = !had || (lower ? value < num(had.value) : value > num(had.value));
    if (best) db.prepare("INSERT INTO best (user_id, board, value, car, at) VALUES (?, ?, ?, ?, ?) ON CONFLICT (user_id, board) DO UPDATE SET value = excluded.value, car = excluded.car, at = excluded.at").run(userId, board, value, car, Date.now());
    return { ok: true as const, rank: rankOf(userId, board) ?? 0, best };
  });
}

export function rankOf(userId: string, board: Board): number | null {
  const [table, where, col] = board === "xp" ? ["profile", "", "xp"] : ["best", "AND board = ?", "value"];
  const args = board === "xp" ? [] : [board], own = db.prepare(`SELECT ${col} AS v FROM ${table} WHERE user_id = ? ${where}`).get(userId, ...args);
  if (!own) return null;
  return 1 + num(db.prepare(`SELECT count(*) AS n FROM ${table} WHERE ${col} ${BOARDS[board].lower ? "<" : ">"} ? ${where}`).get(num(own.v), ...args)?.n);
}

export type Place = { rank: number; name: string; value: number; car: number | null; level: number; at: number | null; picture: number };
export function ranking(board: Board, count = 50): Place[] {
  const rows =
    board === "xp"
      ? db.prepare("SELECT u.displayUsername AS shown, u.username AS name, p.xp AS value, NULL AS car, NULL AS at, p.xp AS xp, p.text FROM profile p JOIN user u ON u.id = p.user_id WHERE p.xp > 0 ORDER BY p.xp DESC, p.synced LIMIT ?").all(count)
      : db.prepare(`SELECT u.displayUsername AS shown, u.username AS name, b.value, b.car, b.at, coalesce(p.xp, 0) AS xp, p.text FROM best b JOIN user u ON u.id = b.user_id LEFT JOIN profile p ON p.user_id = b.user_id WHERE b.board = ? ORDER BY b.value ${BOARDS[board].lower ? "ASC" : "DESC"}, b.at LIMIT ?`).all(board, count);
  let rank = 0;
  return rows.map((r, i) => {
    if (i === 0 || r.value !== rows[i - 1]?.value) rank = i + 1; // the same result, the same place
    return { rank, name: shown(str(r.name), r.shown), value: num(r.value), car: r.car === null ? null : num(r.car), level: levelOf(num(r.xp)).level, at: r.at === null ? null : num(r.at), picture: pictureIn(str(r.text), num(r.xp)) };
  });
}

/** What anybody may see of a player: no address, no id. */
export function publicPlayer(name: string): { id: string; name: string; since: Date; profile: Profile } | null {
  const u = db.prepare("SELECT id, displayUsername, username, createdAt FROM user WHERE username = ?").get(name.toLowerCase());
  return u ? { id: str(u.id), name: shown(str(u.username), u.displayUsername), since: new Date(str(u.createdAt) || num(u.createdAt)), profile: profileOf(str(u.id)) } : null;
}
