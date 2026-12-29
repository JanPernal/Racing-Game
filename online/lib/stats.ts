import "server-only";
import type { User } from "./auth";
import { db, transaction } from "./db";
import { dayOf, weekOf, type Tally } from "./tally";

const num = (v: unknown) => (typeof v === "number" ? v : 0);
const str = (v: unknown) => (typeof v === "string" ? v : "");
const DAY = 86400e3, RELEASES = "https://api.github.com/repos/JanPernal/Racing-Game/releases?per_page=100";

/** Whoever runs the server: OWNER in .env. Without it nobody sees the statistics. */
export const isOwner = (u: User | null) => Boolean(u?.username && process.env.OWNER && u.username === process.env.OWNER.trim().toLowerCase());

/** Only adds to the sums of the day. Past 40 kinds of version somebody is making them up: the rest goes under one name, so that they cannot fill the disk or shut out real ones. */
export function record(t: Tally): void {
  const day = dayOf(Date.now());
  transaction(() => {
    const known = db.prepare("SELECT 1 FROM stat WHERE day = ? AND version = ? AND system = ? LIMIT 1").get(day, t.version, t.system), version = known || num(db.prepare("SELECT count(DISTINCT version || system) AS n FROM stat WHERE day = ?").get(day)?.n) < 40 ? t.version : "other";
    const add = db.prepare("INSERT INTO stat (day, version, system, name, value) VALUES (?, ?, ?, ?, ?) ON CONFLICT (day, version, system, name) DO UPDATE SET value = value + excluded.value");
    for (const [name, value] of t.counts) add.run(day, version, t.system, name, value);
  });
}

/** GitHub counts the downloads of a release, but only as one sum. Noted once an hour, the sums show how many came on which day. */
export async function noteDownloads(): Promise<void> {
  const r = await fetch(RELEASES, { headers: { accept: "application/vnd.github+json", "user-agent": "neon-shuto-server" }, signal: AbortSignal.timeout(15_000), cache: "no-store" });
  if (!r.ok) throw new Error(`GitHub answered ${r.status}`);
  const releases: unknown = await r.json(), day = dayOf(Date.now());
  if (!Array.isArray(releases)) throw new Error("GitHub sent something else");
  transaction(() => {
    const note = db.prepare("INSERT INTO download (day, release, file, total) VALUES (?, ?, ?, ?) ON CONFLICT (day, release, file) DO UPDATE SET total = excluded.total");
    for (const release of releases as { tag_name?: unknown; assets?: unknown }[])
      if (typeof release.tag_name === "string" && Array.isArray(release.assets))
        for (const file of release.assets as { name?: unknown; download_count?: unknown }[]) if (typeof file.name === "string" && Number.isInteger(file.download_count)) note.run(day, release.tag_name, file.name, num(file.download_count));
  });
}

export type Count = { name: string; value: number };
const counts = (rows: Record<string, unknown>[]): Count[] => rows.map((r) => ({ name: str(r.name), value: num(r.value) }));

export function statistics() {
  const now = Date.now(), today = dayOf(now), from = dayOf(now - 29 * DAY);
  const total = (name: string, since = "") => num(db.prepare("SELECT sum(value) AS n FROM stat WHERE name = ? AND day >= ?").get(name, since)?.n);
  const files = db.prepare("SELECT release, file, total FROM download d WHERE day = (SELECT max(day) FROM download WHERE release = d.release AND file = d.file) ORDER BY release DESC, file").all().map((r) => ({ release: str(r.release), file: str(r.file), total: num(r.total) }));
  const perDay = new Map<string, Map<string, number>>();
  for (const r of db.prepare("SELECT day, name, sum(value) AS value FROM stat WHERE day >= ? GROUP BY day, name").all(from)) {
    const d = perDay.get(str(r.day)) ?? new Map<string, number>();
    perDay.set(str(r.day), d.set(str(r.name), num(r.value)));
  }
  const sums = new Map(db.prepare("SELECT day, sum(total) AS n FROM download WHERE day >= ? GROUP BY day").all(dayOf(now - 30 * DAY)).map((r) => [str(r.day), num(r.n)]));
  const days = Array.from({ length: 30 }, (_, i) => {
    const day = dayOf(now - i * DAY), d = perDay.get(day), sum = sums.get(day), before = sums.get(dayOf(now - (i + 1) * DAY));
    return { day, players: d?.get("day") ?? 0, fresh: d?.get("new") ?? 0, opens: d?.get("open") ?? 0, minutes: d?.get("minutes") ?? 0, downloads: sum === undefined || before === undefined ? null : Math.max(0, sum - before) };
  });
  const by = (column: "version" | "system") => counts(db.prepare(`SELECT ${column} AS name, sum(value) AS value FROM stat WHERE name = 'open' AND day >= ? GROUP BY ${column} ORDER BY value DESC`).all(from));
  return {
    downloads: files.reduce((n, f) => n + f.total, 0), files, days,
    players: { today: total("day", today), week: total("week", weekOf(now)), month: total("month", `${today.slice(0, 7)}-01`), ever: total("new") },
    opens: total("open"), unclean: total("unclean"), minutes: total("minutes"), accounts: num(db.prepare("SELECT count(*) AS n FROM user").get()?.n),
    recent: (names: readonly string[]): Count[] => names.map((name) => ({ name, value: total(name, from) })),
    versions: by("version"), systems: by("system"),
  };
}
