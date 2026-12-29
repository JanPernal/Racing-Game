import assert from "node:assert/strict";
import { test } from "node:test";
import { Room } from "../live/room.ts";

function setup(max = 5) {
  const clock = { t: 1_000_000 }, room = new Room(max, () => clock.t);
  const enter = (user: string) => {
    const got = { lines: [] as string[], packets: [] as Buffer[], closed: 0, id: 0 };
    got.id = room.join({ user, name: user, level: 3 }, { text: (l) => got.lines.push(l), bytes: (b) => got.packets.push(Buffer.from(b)), close: () => got.closed++ }) ?? 0;
    return got;
  };
  return { clock, room, enter };
}
const state = (x: number, z: number, v = 30) => {
  const b = Buffer.alloc(48);
  b[0] = 1;
  b[3] = 77;
  b.writeFloatLE(x, 8), b.writeFloatLE(5, 12), b.writeFloatLE(z, 16), b.writeFloatLE(v, 28);
  return b;
};

test("five players see each other, a sixth is turned away", () => {
  const { room, enter } = setup(), all = ["a", "b", "c", "d", "e"].map(enter);
  assert.deepEqual(all.map((p) => p.id), [1, 2, 3, 4, 5]);
  assert.equal(enter("f").id, 0);
  assert.equal(all[0]?.lines.filter((l) => l.startsWith("join")).length, 4);
  assert.equal(all[4]?.lines.filter((l) => l.startsWith("join")).length, 4);
  room.leave(3);
  assert.equal(all[0]?.lines.at(-1), "left 3");
  assert.equal(enter("f").id, 3);
});
test("coming back replaces the old connection", () => {
  const { room, enter } = setup(), a = enter("a"), again = enter("a");
  assert.equal(a.closed, 1);
  assert.equal(room.size, 1);
  assert.equal(again.id, 1);
});
test("positions are passed on under the real sender's number", () => {
  const { room, enter } = setup(), a = enter("a"), b = enter("b");
  assert.ok(room.bytes(a.id, state(100, 200)));
  assert.equal(a.packets.length, 0);
  assert.equal(b.packets[0]?.[3], a.id);
  for (const bad of [state(NaN, 0), state(99999, 0), state(0, 0, 5000), Buffer.alloc(47, 1), Buffer.from([9]), Buffer.alloc(0), Buffer.from([2, 200, 0, 0, 0, 0, 0, 0])]) room.bytes(a.id, bad);
  assert.equal(b.packets.length, 1);
});
test("traffic only goes to whoever is near", () => {
  const { room, enter } = setup(), a = enter("a"), b = enter("b"), c = enter("c"), t = Buffer.alloc(8 + 28);
  room.bytes(a.id, state(0, 0)), room.bytes(b.id, state(300, 0)), room.bytes(c.id, state(2000, 0));
  t[0] = 2, t[1] = 1;
  const before = [b.packets.length, c.packets.length];
  assert.ok(room.bytes(a.id, t));
  assert.deepEqual([b.packets.length, c.packets.length], [(before[0] ?? 0) + 1, before[1]]);
});
test("too much is not passed on, endless nonsense ends the connection", () => {
  const { room, enter } = setup(), a = enter("a"), b = enter("b");
  for (let i = 0; i < 500; i++) assert.ok(room.bytes(a.id, state(1, 1)));
  assert.ok(b.packets.length <= 40);
  let open = true;
  for (let i = 0; i < 200 && open; i++) open = room.bytes(a.id, Buffer.from([9]));
  assert.ok(!open);
});
test("a race: invitation, grid, finish, results", () => {
  const { clock, room, enter } = setup(), a = enter("a");
  room.text(1, "race ring");
  assert.equal(a.lines.at(-1), "race alone");
  const b = enter("b"), c = enter("c");
  room.text(1, "race ring");
  assert.match(b.lines.at(-1) ?? "", /^race gather ring 1 \d+ 1$/);
  room.text(2, "in"), room.text(2, "race circuit");
  assert.equal(b.lines.at(-1), "race busy");
  clock.t += 15_001, room.tick();
  const grid = b.lines.at(-1)?.split(" ") ?? [];
  assert.deepEqual([grid[1], grid[2], ...grid.slice(4)], ["grid", "ring", "1", "2"]);
  assert.equal(Number(grid[3]), clock.t + 9000);
  clock.t += 9000 + 20_000;
  room.text(1, "finish 20"), room.text(1, "finish 200"), room.text(3, "finish 150");
  assert.ok(!c.lines.some((l) => l.startsWith("race finish")), "neither too fast, nor longer than the race, nor by a spectator");
  clock.t += 180_000;
  room.text(1, "finish 199.5");
  assert.equal(c.lines.at(-1), "race finish 1 199.5");
  room.leave(2);
  assert.equal(c.lines.at(-1), "race over");
  room.text(3, "race circuit");
  assert.match(c.lines.at(-1) ?? "", /^race gather circuit 3/);
  room.leave(3);
  assert.equal(a.lines.at(-1), "race off");
});
test("the winner does not wait for ever", () => {
  const { clock, room, enter } = setup(), a = enter("a");
  enter("b");
  room.text(1, "race circuit"), room.text(2, "in");
  clock.t += 9000 + 100_000;
  room.text(1, "finish 99.9");
  room.tick();
  assert.equal(a.lines.at(-1), "race finish 1 99.9");
  clock.t += 91_000, room.tick();
  assert.equal(a.lines.at(-1), "race over");
});
test("a place is not kept for somebody who says nothing", () => {
  const { room, enter, clock } = setup(), a = enter("a"), b = enter("b");
  clock.t += 50_000;
  room.bytes(a.id, state(0, 0));
  clock.t += 20_000;
  assert.deepEqual(room.idle(), [b.id]);
});
test("nobody can put cars in front of a player far away", () => {
  const { room, enter } = setup(), a = enter("a"), b = enter("b");
  room.bytes(a.id, state(0, 0)), room.bytes(b.id, state(600, 0));
  const cars = (x: number) => {
    const d = Buffer.alloc(36);
    d[0] = 2, d[1] = 1;
    d.writeFloatLE(x, 12);
    return d;
  };
  const had = b.packets.length;
  room.bytes(a.id, cars(500));
  assert.equal(b.packets.length, had + 1);
  room.bytes(a.id, cars(2000));
  assert.equal(b.packets.length, had + 1);
});
test("pictures and banners are passed on, and games that know none still fit in", () => {
  const { room, enter } = setup(), a = enter("a"), b = enter("b");
  room.text(a.id, "look 1 2 3 14 5");
  assert.equal(b.lines.at(-1), "look 1 1 2 3 14 5");
  room.text(b.id, "look 4 5 6");
  assert.equal(a.lines.at(-1), "look 2 4 5 6 0 0");
  room.text(a.id, "look 1 2 3 999 5");
  assert.equal(b.lines.at(-1), "look 1 1 2 3 14 5");
  assert.equal(enter("c").lines.find((l) => l.startsWith("join 1")), "join 1 a 3 1 2 3 14 5");
});
