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

/** secret: players are not told what it takes before they have done it. */
export type Goal = { key: string; name: string; how: string; xp: number; secret?: boolean };
export const GOALS: readonly Goal[] = [
  { key: "roads10", name: "GETTING AROUND", how: "Find 10 named roads", xp: 200 },
  { key: "roads50", name: "LOCAL DRIVER", how: "Find 50 named roads", xp: 600 },
  { key: "roadsall", name: "CARTOGRAPHER", how: "Find every named road", xp: 2500 },
  { key: "map25", name: "A QUARTER OF THE MAP", how: "Drive 25 % of all roads", xp: 800 },
  { key: "map50", name: "HALF THE MAP", how: "Drive 50 % of all roads", xp: 1800 },
  { key: "map75", name: "THREE QUARTERS", how: "Drive 75 % of all roads", xp: 3500 },
  { key: "map100", name: "NOTHING LEFT TO FIND", how: "Drive every road from end to end", xp: 6000 },
  { key: "km100", name: "WARMED UP", how: "Drive 100 km", xp: 300 },
  { key: "km1000", name: "LONG HAUL", how: "Drive 1000 km", xp: 2000 },
  { key: "km5000", name: "MARRIED TO THE ROAD", how: "Drive 5000 km", xp: 5000 },
  { key: "pass100", name: "THROUGH THE GAP", how: "Overtake 100 cars closely", xp: 300 },
  { key: "pass1000", name: "TRAFFIC SURGEON", how: "Overtake 1000 cars closely", xp: 1500 },
  { key: "pass5000", name: "PART OF THE TRAFFIC", how: "Overtake 5000 cars closely", xp: 4000 },
  { key: "score50k", name: "NO HESITATION", how: "Bank 50,000 points in one run", xp: 400 },
  { key: "score250k", name: "FLOW", how: "Bank 250,000 points in one run", xp: 1200 },
  { key: "score1m", name: "UNTOUCHABLE", how: "Bank 1,000,000 points in one run", xp: 4000 },
  { key: "mult20", name: "TWENTYFOLD", how: "Reach the highest multiplier, x20", xp: 1500 },
  { key: "drift1", name: "SLIDER", how: "Drift 1 km in all, crashes do not count", xp: 300 },
  { key: "driftlong", name: "HOLD IT", how: "Hold a single drift for 200 m", xp: 600 },
  { key: "drift25", name: "SIDEWAYS", how: "Drift 25 km in all, crashes do not count", xp: 2500 },
  { key: "night100", name: "NIGHT SHIFT", how: "Drive 100 km at night", xp: 500 },
  { key: "rain100", name: "WET FEET", how: "Drive 100 km in the rain", xp: 500 },
  { key: "win1", name: "FIRST WIN", how: "Win a race", xp: 300 },
  { key: "win10", name: "REGULAR ON THE PODIUM", how: "Win 10 races", xp: 1200 },
  { key: "win50", name: "HARD TO BEAT", how: "Win 50 races", xp: 4000 },
  { key: "kmh300", name: "THREE HUNDRED", how: "Reach 300 km/h", xp: 400 },
  { key: "crash1", name: "THAT WAS A WALL", how: "Have a crash nobody drives away from", xp: 50 },
  { key: "online1", name: "NOT ALONE", how: "Drive online for the first time", xp: 300 },
  { key: "onlinewin", name: "STREET KING", how: "Win a race against other players", xp: 1000 },
  { key: "onlinewin10", name: "KNOWN BY NAME", how: "Win 10 races against other players", xp: 3000 },
  { key: "level10", name: "NO LONGER NEW", how: "Reach level 10", xp: 500 },
  { key: "level25", name: "VETERAN", how: "Reach level 25", xp: 1500 },
  { key: "train1", name: "THE LAST TRAIN HOME", how: "Be pushed along by a train for 1 km", xp: 1500, secret: true },
  { key: "g100", name: "HUNDRED G", how: "Hit something with 100 G", xp: 300, secret: true },
  { key: "g200", name: "FLAT AS A FAN", how: "Hit something with 200 G", xp: 800, secret: true },
  { key: "water1", name: "SUBMARINE", how: "Take the car under water", xp: 200, secret: true },
  { key: "water10", name: "FRIEND OF THE KOI", how: "Take the car under water 10 times", xp: 600, secret: true },
  { key: "air2", name: "PAPER CRANE", how: "Stay in the air for 2 seconds", xp: 500, secret: true },
  { key: "roof3", name: "UPSIDE DOWN", how: "Lie on the roof for 3 seconds", xp: 300, secret: true },
  { key: "back1", name: "WRONG WAY ROUND", how: "Drive 1 km backwards without stopping", xp: 600, secret: true },
  { key: "against15", name: "SWIMMING UPSTREAM", how: "Pass 15 oncoming cars in one run", xp: 1000, secret: true },
  { key: "lost100k", name: "SO CLOSE", how: "Lose a run worth 100,000 points", xp: 400, secret: true },
  { key: "secrets", name: "MOON RABBIT", how: "Find 5 hidden achievements", xp: 1500 },
];

/** A picture or banner of a player, in the order of src/badges.cpp: its place in the list is what the game sends. Worn from a level on, or for an achievement. The files in public/badges come from build/game_test --badges. */
export type Badge = { key: string; name: string; level: number; goal?: string };
export const PICTURES: readonly Badge[] = [
  { key: "fuji", name: "MOUNT FUJI", level: 0 },
  { key: "torii", name: "TORII", level: 0 },
  { key: "sakura", name: "CHERRY BLOSSOM", level: 0 },
  { key: "wave", name: "THE WAVE", level: 0 },
  { key: "daruma", name: "DARUMA", level: 0 },
  { key: "lantern", name: "PAPER LANTERN", level: 0 },
  { key: "koi", name: "KOI", level: 0 },
  { key: "fox", name: "FOX MASK", level: 0 },
  { key: "fan", name: "FOLDING FAN", level: 0 },
  { key: "onigiri", name: "ONIGIRI", level: 0 },
  { key: "maple", name: "MAPLE LEAF", level: 2 },
  { key: "bamboo", name: "BAMBOO", level: 6 },
  { key: "wagasa", name: "PAPER UMBRELLA", level: 10 },
  { key: "ramen", name: "MIDNIGHT RAMEN", level: 14 },
  { key: "pagoda", name: "PAGODA", level: 18 },
  { key: "crane", name: "PAPER CRANE", level: 22 },
  { key: "cat", name: "LUCKY CAT", level: 26 },
  { key: "star", name: "THROWING STAR", level: 30 },
  { key: "bonsai", name: "BONSAI", level: 34 },
  { key: "oni", name: "ONI", level: 38 },
  { key: "compass", name: "PATHFINDER", level: 0, goal: "map25" },
  { key: "milestone", name: "HALFWAY STONE", level: 0, goal: "map50" },
  { key: "castle", name: "WHITE CASTLE", level: 0, goal: "map75" },
  { key: "summit", name: "GOLDEN SUMMIT", level: 0, goal: "map100" },
  { key: "kabuto", name: "KABUTO", level: 0, goal: "onlinewin" },
  { key: "rabbit", name: "MOON RABBIT", level: 0, goal: "secrets" },
  { key: "drift", name: "SIDEWAYS", level: 0, goal: "drift25" },
  { key: "train", name: "LAST TRAIN", level: 0, goal: "train1" },
];
export const BANNERS: readonly Badge[] = [
  { key: "redfuji", name: "RED FUJI", level: 0 },
  { key: "seagate", name: "GATE IN THE SEA", level: 0 },
  { key: "branch", name: "BLOSSOM BRANCH", level: 0 },
  { key: "seigaiha", name: "BLUE WAVES", level: 0 },
  { key: "grove", name: "BAMBOO GROVE", level: 0 },
  { key: "expressway", name: "NIGHT EXPRESSWAY", level: 0 },
  { key: "alley", name: "LANTERN ALLEY", level: 0 },
  { key: "autumn", name: "AUTUMN", level: 0 },
  { key: "snow", name: "SNOW PASS", level: 0 },
  { key: "clouds", name: "GILDED CLOUDS", level: 0 },
  { key: "pond", name: "KOI POND", level: 4 },
  { key: "tea", name: "TEA FIELDS", level: 8 },
  { key: "cranes", name: "FLIGHT OF CRANES", level: 12 },
  { key: "city", name: "CITY LIGHTS", level: 16 },
  { key: "moon", name: "HARVEST MOON", level: 20 },
  { key: "asanoha", name: "HEMP LEAF", level: 24 },
  { key: "pines", name: "PINE COAST", level: 28 },
  { key: "dawn", name: "PAGODA AT DAWN", level: 32 },
  { key: "fireworks", name: "SUMMER FIREWORKS", level: 36 },
  { key: "storm", name: "THUNDER", level: 40 },
  { key: "oldmap", name: "OLD MAP", level: 0, goal: "map25" },
  { key: "touge", name: "MOUNTAIN ROAD", level: 0, goal: "map50" },
  { key: "town", name: "CASTLE TOWN", level: 0, goal: "map75" },
  { key: "sea", name: "SEA OF CLOUDS", level: 0, goal: "map100" },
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
