import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { COUNTED, dayOf, parseTally, weekOf } from "../lib/tally.ts";

test("reads what the game sends", () => {
  const t = parseTally("stats 1\nversion 0.2.0\nsystem mac\nnew 1\nopen 2\ncar9 7\n");
  assert.deepEqual([t?.version, t?.system, [...(t?.counts ?? [])]], ["0.2.0", "mac", [["new", 1], ["open", 2], ["car9", 7]]]);
});
test("nonsense is left out", () => {
  for (const bad of ["", "stats 2\nversion 0.2.0\nsystem mac\nopen 1", "stats 1\nversion <b>\nsystem mac\nopen 1", "stats 1\nversion 0.2.0\nsystem amiga\nopen 1", "stats 1\nversion 0.2.0\nsystem mac\nname janor", "stats 1\nversion 0.2.0\nsystem mac\n" + "open 1\n".repeat(99)]) assert.equal(parseTally(bad), null);
  assert.deepEqual([...(parseTally("stats 1\nversion 0.2.0\nsystem mac\nopen 999999\nday 50\nminutes -5\nring 1e9\n__proto__ 4\n")?.counts ?? [])], [["open", 200], ["day", 1]]);
});
test("the game counts nothing that the server does not know", () => {
  const read = (f: string) => readFileSync(new URL(`../../src/${f}`, import.meta.url), "utf8"), game = read("game.cpp") + read("online.cpp");
  const used = [...game.matchAll(/tally\.add\("([a-z]+)"\)/g)].map((m) => m[1] ?? "");
  assert.ok(used.includes("minutes") && used.includes("finished") && used.includes("online"));
  for (const name of [...used, "circuit", "ring", "roam", "attack", "slow", "fair", "smooth", "low", "medium", "high", "ultra", "car0", "car9", "new", "unclean", "open", "day", "week", "month"]) assert.ok(COUNTED.has(name), name);
});
test("weeks begin on Monday", () => {
  assert.equal(dayOf(Date.UTC(2026, 11, 28, 23)), "2026-12-28");
  assert.deepEqual([[2026, 11, 28], [2027, 0, 3], [2027, 0, 4]].map(([y = 0, m = 0, d = 0]) => weekOf(Date.UTC(y, m, d, 12))), ["2026-12-28", "2026-12-28", "2027-01-04"]);
});
