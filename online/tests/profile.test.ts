import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { BANNERS, GOALS, levelOf, needed, PICTURES } from "../lib/game.ts";
import { empty, merge, namedRoads, parse, pieces, sum, write, type Profile } from "../lib/profile.ts";

const file = (n: string) => readFileSync(new URL(`profiles/${n}.txt`, import.meta.url), "utf8");
const read = (t: string): Profile => parse(t) ?? assert.fail("not a profile");
const facts = (t: string) => t.split("\n").filter((l) => l && !l.startsWith("device ")).sort();

test("merges like the game does", () => {
  // tests/game_test.cpp checks the same three files
  const p = read(file("a"));
  merge(p, read(file("b")));
  assert.deepEqual(facts(write(p)), facts(file("both")));
});
test("the order does not matter and repeating changes nothing", () => {
  const a = read(file("a")), b = read(file("b")), x = empty(), y = empty();
  merge(x, a), merge(x, b), merge(y, b), merge(y, a);
  assert.equal(sum(x, "xp"), sum(y, "xp"));
  assert.equal(pieces(x), pieces(y));
  const once = write(x);
  merge(x, a), merge(x, b);
  assert.equal(write(x), once);
  assert.ok(namedRoads(x) >= 3);
});
test("a road that an update made longer or shorter loses nothing", () => {
  const p = empty(), old = read("neon-shuto-profile 1\nroad 20 fffff R 1\n"), now = read("neon-shuto-profile 1\nroad 40 0000000008 R 1\n");
  merge(p, old), merge(p, now), merge(p, old);
  assert.deepEqual(facts(write(p)), ["neon-shuto-profile 1", "road 20 fffff R 1", "road 40 0000000008 R 1"]);
  assert.equal(pieces(p), 20);
});
test("a profile stays small, whatever is sent", () => {
  const p = empty();
  for (let k = 0; k < 20; k++) {
    let t = "neon-shuto-profile 1\n";
    for (let i = 0; i < 200; i++) t += `road 3999 ${"f".repeat(1000)} Road ${k}_${i} 1\nsum k${i} d${k}_${i} 5\nodd ${k} ${i} ${"x".repeat(300)}\n`;
    merge(p, read(t));
  }
  assert.ok(write(p).length < 256 * 1024, `${write(p).length} bytes`);
});
test("experience only grows as fast as allowed, and is made up later", () => {
  const p = empty(), much = read("neon-shuto-profile 1\nsum xp one 900\nsum xp two 900\n");
  merge(p, much, 1000);
  assert.equal(sum(p, "xp"), 1000);
  merge(p, much, 300);
  assert.equal(sum(p, "xp"), 1300);
  merge(p, much, 5000);
  assert.equal(sum(p, "xp"), 1800);
});
test("nonsense does no harm", () => {
  assert.equal(parse("hello"), null);
  const p = read("neon-shuto-profile 1\nsum xp a -5\nsum xp a NaN\nsum __proto__ a 5\nlow race.ring 1e9\nroad 99999999 ff X 1\nroad 8 zz X 1\nroad 8 ff\ndone <b>\nowner a b\n" + "x\n".repeat(5000));
  assert.equal(sum(p, "xp"), 0);
  assert.equal(p.low.size, 0);
  assert.equal(p.roads.size, 0);
  assert.equal(p.done.size, 0);
  assert.ok(p.other.length <= 200);
});
test("levels and achievements are the same as in the game", () => {
  const source = readFileSync(new URL("../../src/profile.cpp", import.meta.url), "utf8"), header = readFileSync(new URL("../../src/profile.h", import.meta.url), "utf8");
  for (const g of GOALS) assert.ok(source.includes(`{"${g.key}", "${g.name}", "${g.how}", ${g.xp},`), g.key);
  assert.deepEqual([...source.matchAll(/\{"([a-z0-9]+)", "[^"]+", "[^"]+", \d+, "[a-z0-9]+", [-0-9.]+, true\}/g)].map((m) => m[1]), GOALS.filter((g) => g.secret).map((g) => g.key));
  assert.equal(source.split("goals() { static")[1]?.split("return G;")[0]?.match(/\{"/g)?.length, GOALS.length);
  assert.ok(header.includes("return 1000 + 250 * (level - 1);"));
  assert.equal(needed(3), 1500);
  assert.deepEqual([levelOf(999).level, levelOf(1000).level, levelOf(2250).level], [1, 2, 3]);
});
test("pictures and banners are the same as in the game, in the same order, and there is a file for each", () => {
  const source = readFileSync(new URL("../../src/badges.cpp", import.meta.url), "utf8").split("return banner ? B : E")[0] ?? "", at = source.indexOf("std::vector<Badge> B =");
  for (const [list, text, mark] of [[PICTURES, source.slice(0, at), "e"], [BANNERS, source.slice(at), "b"]] as const) {
    const game = [...text.matchAll(/\{"([a-z]+)", "([^"]+)", (\d+), (?:0|"([a-z0-9]+)")\}/g)].map(([, key, name, level, goal]) => ({ key, name, level: Number(level), ...(goal ? { goal } : {}) }));
    assert.deepEqual(game, list);
    for (const b of list) {
      assert.ok(!b.goal || GOALS.some((g) => g.key === b.goal), b.key);
      assert.ok(readFileSync(new URL(`../public/badges/${mark}-${b.key}.svg`, import.meta.url), "utf8").startsWith("<svg"));
    }
    assert.ok(list.filter((b) => !b.goal && b.level === 0).length === 10 && list.length <= 100);
  }
});
