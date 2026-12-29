// The game's anonymous statistics: Tally in ../../src/online.cpp sends sums, one a line, and nothing that tells who or which computer it was.

/** What is counted, and the most that one message may add: a message holds ten minutes, or what gathered while there was no network. */
export const COUNTED: ReadonlyMap<string, number> = new Map([
  ["new", 1], ["day", 1], ["week", 1], ["month", 1],
  ["open", 200], ["unclean", 200],
  ["circuit", 500], ["ring", 500], ["roam", 500], ["attack", 500], ["online", 500], ["finished", 500],
  ["minutes", 3000], ["slow", 3000], ["fair", 3000], ["smooth", 3000], ["low", 3000], ["medium", 3000], ["high", 3000], ["ultra", 3000],
  ...Array.from({ length: 10 }, (_, i): [string, number] => [`car${i}`, 3000]),
]);

export type Tally = { version: string; system: "mac" | "windows"; counts: Map<string, number> };
export function parseTally(text: string): Tally | null {
  const lines = text.split("\n");
  if (lines[0] !== "stats 1" || lines.length > 60) return null;
  let version = "", system: Tally["system"] | null = null;
  const counts = new Map<string, number>();
  for (const line of lines.slice(1)) {
    const [key = "", value = ""] = line.split(" "), most = COUNTED.get(key);
    if (key === "version" && /^\d{1,3}\.\d{1,3}\.\d{1,3}$/.test(value)) version = value;
    else if (key === "system" && (value === "mac" || value === "windows")) system = value;
    else if (most !== undefined && /^[1-9]\d{0,8}$/.test(value)) counts.set(key, Math.min(most, Number(value)));
  }
  return version && system && counts.size > 0 ? { version, system, counts } : null;
}

/** Days are in UTC, as in the game. */
export const dayOf = (time: number) => new Date(time).toISOString().slice(0, 10);
/** The Monday of that day's week. */
export const weekOf = (time: number) => dayOf(time - ((Math.floor(time / 86400e3) + 3) % 7) * 86400e3);
