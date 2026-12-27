// What the website and the server know about the game. The game has the same lists in src/profile.cpp; tests/profile.test.ts compares them.

/** Bumped together with Online::PROTOCOL in src/online.h whenever old and new games could not talk to each other. */
export const PROTOCOL = 1;

export type Board = "race.circuit" | "race.ring" | "score" | "xp";
export const BOARDS: Record<Board, { name: string; about: string; lower: boolean }> = {
  "race.ring": { name: "Shuto Ring", about: "One lap of the expressway", lower: true },
  "race.circuit": { name: "Neon Circuit", about: "Two laps through the city", lower: true },
  score: { name: "Traffic attack", about: "Most points banked in one run", lower: false },
  xp: { name: "Experience", about: "All-time experience and level", lower: false },
};
export const isBoard = (v: string): v is Board => Object.hasOwn(BOARDS, v);

export const CARS = 10;
/** Pieces of road on the whole map, 50 m each, and roads with a name. */
export const MAP = { pieces: 6689, named: 127 };

export type Goal = { key: string; name: string; how: string; xp: number };
export const GOALS: readonly Goal[] = [
  { key: "roads10", name: "GETTING AROUND", how: "Find 10 named roads", xp: 200 },
  { key: "roads50", name: "LOCAL DRIVER", how: "Find 50 named roads", xp: 600 },
  { key: "roadsall", name: "CARTOGRAPHER", how: "Find every named road", xp: 2500 },
  { key: "map25", name: "A QUARTER OF THE MAP", how: "Drive 25 % of all roads", xp: 800 },
  { key: "map100", name: "NOTHING LEFT TO FIND", how: "Drive every road from end to end", xp: 6000 },
  { key: "km100", name: "WARMED UP", how: "Drive 100 km", xp: 300 },
  { key: "km1000", name: "LONG HAUL", how: "Drive 1000 km", xp: 2000 },
  { key: "pass100", name: "THROUGH THE GAP", how: "Overtake 100 cars closely", xp: 300 },
  { key: "pass1000", name: "TRAFFIC SURGEON", how: "Overtake 1000 cars closely", xp: 1500 },
  { key: "score50k", name: "NO HESITATION", how: "Bank 50,000 points in one run", xp: 400 },
  { key: "score250k", name: "FLOW", how: "Bank 250,000 points in one run", xp: 1200 },
  { key: "score1m", name: "UNTOUCHABLE", how: "Bank 1,000,000 points in one run", xp: 4000 },
  { key: "win1", name: "FIRST WIN", how: "Win a race", xp: 300 },
  { key: "win10", name: "REGULAR ON THE PODIUM", how: "Win 10 races", xp: 1200 },
  { key: "kmh300", name: "THREE HUNDRED", how: "Reach 300 km/h", xp: 400 },
  { key: "crash1", name: "THAT WAS A WALL", how: "Have a crash nobody drives away from", xp: 50 },
  { key: "online1", name: "NOT ALONE", how: "Drive online for the first time", xp: 300 },
  { key: "onlinewin", name: "STREET KING", how: "Win a race against other players", xp: 1000 },
];

/** Experience from this level to the next, as in Profile::needed. */
export const needed = (level: number) => 1000 + 250 * (level - 1);
export function levelOf(xp: number): { level: number; into: number; next: number } {
  let level = 1;
  while (level < 9999 && xp >= needed(level)) xp -= needed(level++);
  return { level, into: xp, next: needed(level) };
}

export function formatTime(seconds: number): string {
  const ms = Math.round(seconds * 1000);
  return `${Math.floor(ms / 60000)}:${String(Math.floor(ms / 1000) % 60).padStart(2, "0")}.${String(ms % 1000).padStart(3, "0")}`;
}
export const formatValue = (board: Board, v: number) =>
  board === "score" ? Math.round(v).toLocaleString("en") : board === "xp" ? `${Math.round(v).toLocaleString("en")} XP` : formatTime(v);
