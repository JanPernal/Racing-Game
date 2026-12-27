// The player's profile as text, one fact per line: the same format as src/profile.cpp in the game. Merging never loses anything,
// gives the same result in any order and changes nothing when repeated,
// so the game may send its copy as often as it likes. A road that an update has made longer or shorter is kept once per length: nothing
// is rounded away here, and each version of the game works out its own share.
// A later version must put new facts into sum, low, high or done. Lines of any other kind are only kept: one that changed would pile up.

export type Road = { name: string; n: number; on: boolean[] };
export type Profile = {
  owner: string;
  sums: Map<string, Map<string, number>>; // name -> copy of the game -> value
  low: Map<string, number>;
  high: Map<string, number>;
  done: Set<string>;
  roads: Map<string, Road>; // by length and name
  other: string[]; // lines of a later version, kept as they are
};
const HEAD = "neon-shuto-profile ";
const LIMIT = { sums: 64, devices: 64, totals: 1024, bests: 128, done: 256, roads: 3000, pieces: 40_000, other: 200 }; // far above what the game writes (the map has 6689 pieces), and small enough to read in a moment
const plain = (s: string | undefined): s is string => s !== undefined && /^[A-Za-z0-9_.-]{1,64}$/.test(s);
const number = (s: string | undefined) => (s !== undefined && /^-?\d{1,15}(\.\d{1,6})?$/.test(s) ? Number(s) : NaN);

export const empty = (): Profile => ({ owner: "", sums: new Map(), low: new Map(), high: new Map(), done: new Set(), roads: new Map(), other: [] });

export function parse(text: string): Profile | null {
  const lines = text.split(/\r?\n/);
  if (!lines[0]?.startsWith(HEAD)) return null;
  const p = empty();
  for (const line of lines.slice(1)) {
    if (!line) continue;
    const [kind, a, b, c] = line.split(" ");
    let ok = false;
    if (kind === "device") continue; // names one copy of the game, means nothing here
    if (kind === "owner" && plain(a)) {
      p.owner = a;
      ok = true;
    } else if (kind === "sum" && plain(a) && plain(b)) {
      const v = number(c);
      if (v >= 0) {
        if (fits(p, a, b)) p.sums.set(a, (p.sums.get(a) ?? new Map<string, number>()).set(b, Math.max(p.sums.get(a)?.get(b) ?? 0, v)));
        ok = true;
      }
    } else if ((kind === "low" || kind === "high") && plain(a)) {
      const v = number(b);
      if (!Number.isNaN(v)) {
        if (p[kind].size < LIMIT.bests) p[kind].set(a, v);
        ok = true;
      }
    } else if (kind === "done" && plain(a)) {
      if (p.done.size < LIMIT.done) p.done.add(a);
      ok = true;
    } else if (kind === "road") {
      const n = number(a), name = line.split(" ").slice(3).join(" ");
      if (Number.isInteger(n) && n > 0 && n < 4000 && b && b.length === Math.floor((n + 3) / 4) && /^[0-9a-f]+$/.test(b) && name && name.length < 90) {
        const on = Array.from({ length: n }, (_, i) => ((parseInt(b[i >> 2] ?? "0", 16) >> (i & 3)) & 1) === 1);
        addRoad(p, { name, n, on });
        ok = true;
      }
    }
    if (!ok && p.other.length < LIMIT.other && line.length < 400) p.other.push(line);
  }
  return p;
}

const count = <T>(all: Iterable<T>, of: (one: T) => number) => {
  let n = 0;
  for (const one of all) n += of(one);
  return n;
};
/** Is there room for this total? */
function fits(p: Profile, k: string, device: string): boolean {
  const m = p.sums.get(k);
  return m?.has(device) || ((m ? m.size < LIMIT.devices : p.sums.size < LIMIT.sums) && count(p.sums.values(), (v) => v.size) < LIMIT.totals);
}
function addRoad(p: Profile, road: Road) {
  const key = `${road.n} ${road.name}`, r = p.roads.get(key);
  if (r) r.on = r.on.map((on, i) => on || road.on[i] === true);
  else if (p.roads.size < LIMIT.roads && count(p.roads.values(), (o) => o.n) + road.n <= LIMIT.pieces) p.roads.set(key, { ...road, on: [...road.on] });
}

const digits = (v: number) => String(Number(v.toFixed(3)));
export function write(p: Profile): string {
  const out = [HEAD + "1"];
  if (p.owner) out.push(`owner ${p.owner}`);
  for (const [k, m] of p.sums) for (const [d, v] of m) out.push(`sum ${k} ${d} ${digits(v)}`);
  for (const [k, v] of p.low) out.push(`low ${k} ${digits(v)}`);
  for (const [k, v] of p.high) out.push(`high ${k} ${digits(v)}`);
  for (const k of p.done) out.push(`done ${k}`);
  for (const r of p.roads.values()) {
    if (!r.on.includes(true)) continue;
    let hex = "";
    for (let i = 0; i < r.n; i += 4) hex += [0, 1, 2, 3].reduce((v, q) => v | (r.on[i + q] ? 1 << q : 0), 0).toString(16);
    out.push(`road ${r.n} ${hex} ${r.name}`);
  }
  return [...out, ...p.other].join("\n") + "\n";
}

/** Takes what the game sent into the stored profile. `room`: how much experience may be new, so that nobody reaches level 500 in a day. Returns what is left of it. */
export function merge(into: Profile, from: Profile, room = Infinity): number {
  for (const [k, m] of from.sums)
    for (const [d, v] of m) {
      if (!fits(into, k, d)) continue;
      const t = into.sums.get(k) ?? new Map<string, number>();
      const had = t.get(d) ?? 0;
      let more = Math.max(0, v - had);
      if (k === "xp") {
        more = Math.min(more, room);
        room -= more;
      }
      into.sums.set(k, t.set(d, had + more));
    }
  for (const [k, v] of from.low) if (into.low.has(k) || into.low.size < LIMIT.bests) into.low.set(k, Math.min(into.low.get(k) ?? Infinity, v));
  for (const [k, v] of from.high) if (into.high.has(k) || into.high.size < LIMIT.bests) into.high.set(k, Math.max(into.high.get(k) ?? -Infinity, v));
  for (const k of from.done) if (into.done.size < LIMIT.done) into.done.add(k);
  for (const r of from.roads.values()) addRoad(into, r);
  for (const l of from.other) if (!into.other.includes(l) && into.other.length < LIMIT.other) into.other.push(l);
  return room;
}

export const sum = (p: Profile, k: string) => [...(p.sums.get(k)?.values() ?? [])].reduce((a, b) => a + b, 0);
export function pieces(p: Profile): number {
  const most = new Map<string, number>(); // of the lengths a road has had, the one of which most is known
  for (const r of p.roads.values()) most.set(r.name, Math.max(most.get(r.name) ?? 0, count(r.on, Number)));
  return count(most.values(), (n) => n);
}
export const namedRoads = (p: Profile) => new Set([...p.roads.values()].filter((r) => !r.name.startsWith("Side Street ") && r.on.includes(true)).map((r) => r.name.replace(/ \d+$/, ""))).size;
