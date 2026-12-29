// Who is on the road right now and what the others get to know of it. No network code in here, so that it can be tested by itself.
// Words travel as text lines, positions as small binary packets that are checked and passed on. The other end is src/online.cpp.

export type Sender = { text(line: string): void; bytes(data: Uint8Array): void; close(): void }; // close: the player has come in again from somewhere else
export type Who = { user: string; name: string; level: number };
type Player = Who & { id: number; out: Sender; look: string; x: number; y: number; z: number; at: number; quota: Map<string, { n: number; since: number }>; bad: number };
type Race = { course: "circuit" | "ring"; host: number; phase: "gather" | "run"; at: number; in: number[]; done: Map<number, number> };

export const STATE = 1, TRAFFIC = 2;
const STATE_SIZE = 48, CAR_SIZE = 28, MOST_CARS = 80;
const LAND = 3700, FASTEST = 180, NEAR = 700, OWN = 1000, IDLE = 60_000; // metres, metres per second, how far away traffic still matters to somebody and may be from who brings it along, ms without a position until the place is free again
const GATHER = 15_000, LINE_UP = 9_000, PATIENCE = 90_000; // ms: to join a race, to form the grid and count down, to finish after the winner
const FASTEST_RACE = { circuit: 60, ring: 120 };

export class Room {
  private players = new Map<number, Player>();
  private race: Race | null = null;
  readonly max: number;
  private readonly now: () => number;
  constructor(max: number, now: () => number = Date.now) {
    this.max = max;
    this.now = now;
  }
  get size(): number {
    return this.players.size;
  }
  names(): string[] {
    return [...this.players.values()].map((p) => p.name);
  }

  /** The number of the new player, or null if there is no room. Somebody who is already here comes back in place of the old connection. */
  join(who: Who, out: Sender): number | null {
    for (const p of this.players.values()) if (p.user === who.user) {
      this.leave(p.id);
      p.out.close();
    }
    if (this.players.size >= this.max) return null;
    let id = 1;
    while (this.players.has(id)) id++;
    const p: Player = { ...who, id, out, look: "0 0 0 0 0", x: 0, y: -400, z: 0, at: this.now(), quota: new Map(), bad: 0 };
    out.text(`hello ${id} ${this.now()} ${this.max}`);
    for (const o of this.players.values()) out.text(this.card(o));
    this.players.set(id, p);
    this.tell(this.card(p), id);
    if (this.race?.phase === "gather") out.text(this.invitation(this.race));
    return id;
  }
  private card = (p: Player) => `join ${p.id} ${p.name} ${p.level} ${p.look}`;
  private invitation = (r: Race) => `race gather ${r.course} ${r.host} ${r.at} ${r.in.join(" ")}`;

  leave(id: number): void {
    if (!this.players.delete(id)) return;
    this.tell(`left ${id}`);
    this.quit(id);
  }
  private tell(line: string, but = 0): void {
    for (const p of this.players.values()) if (p.id !== but) p.out.text(line);
  }
  private allowed(p: Player, what: string, perSecond: number): boolean {
    const t = this.now(), q = p.quota.get(what);
    if (!q || t - q.since >= 1000) {
      p.quota.set(what, { n: 1, since: t });
      return true;
    }
    return ++q.n <= perSecond;
  }

  /** False: this connection sends nonsense and should be closed. */
  text(id: number, line: string): boolean {
    const p = this.players.get(id);
    if (!p) return false;
    if (!this.allowed(p, "text", 20)) return ++p.bad < 100;
    const [word, a, b, c, d = "0", e = "0"] = line.split(" ");
    if (word === "ping" && /^\d{1,15}$/.test(a ?? "")) p.out.text(`pong ${a} ${this.now()}`);
    else if (word === "look" && [a, b, c, d, e].every((v) => /^\d{1,2}$/.test(v ?? ""))) {
      p.look = `${a} ${b} ${c} ${d} ${e}`; // car, paint, glow, and since 0.2.0 picture and banner. Older games send three and read three
      this.tell(`look ${id} ${p.look}`, id);
    } else if (word === "race" && (a === "circuit" || a === "ring")) {
      if (!this.race && this.players.size > 1) {
        this.race = { course: a, host: id, phase: "gather", at: this.now() + GATHER, in: [id], done: new Map() };
        this.tell(this.invitation(this.race));
      } else p.out.text(this.race ? "race busy" : "race alone");
    } else if (word === "in") {
      const r = this.race;
      if (r?.phase === "gather" && !r.in.includes(id)) {
        r.in.push(id);
        this.tell(this.invitation(r));
        if (r.in.length === this.players.size) this.start();
      }
    } else if (word === "out") this.quit(id);
    else if (word === "finish" && /^\d{1,5}(\.\d{1,3})?$/.test(a ?? "")) {
      const r = this.race, t = Number(a);
      if (r?.phase === "run" && r.in.includes(id) && !r.done.has(id) && t >= FASTEST_RACE[r.course] && t <= (this.now() - r.at) / 1000 + 3) {
        r.done.set(id, t);
        this.tell(`race finish ${id} ${t}`);
        this.tick();
      }
    } else return ++p.bad < 100;
    return true;
  }

  private start(): void {
    const r = this.race;
    if (!r) return;
    if (r.in.length < 2) {
      this.tell("race off");
      this.race = null;
      return;
    }
    r.phase = "run";
    r.at = this.now() + LINE_UP;
    this.tell(`race grid ${r.course} ${r.at} ${r.in.join(" ")}`);
  }
  private quit(id: number): void {
    const r = this.race;
    if (!r?.in.includes(id)) return;
    if (r.phase === "gather") {
      r.in = r.in.filter((i) => i !== id);
      if (r.in.length === 0 || r.host === id) {
        this.tell("race off");
        this.race = null;
      } else this.tell(this.invitation(r));
    } else if (!r.done.has(id)) {
      r.in = r.in.filter((i) => i !== id);
      this.tell(`race out ${id}`);
      this.tick();
    }
  }
  /** Who has not said for a while where they are: the game does so all the time, in menus too. */
  idle(): number[] {
    return [...this.players.values()].filter((p) => this.now() - p.at > IDLE).map((p) => p.id);
  }
  /** Called a few times a second. */
  tick(): void {
    const r = this.race, t = this.now();
    if (!r) return;
    if (r.phase === "gather") {
      if (t >= r.at) this.start();
      return;
    }
    const first = Math.min(...r.done.values());
    if (r.in.every((i) => r.done.has(i)) || (r.done.size > 0 && t > r.at + first * 1000 + PATIENCE) || t > r.at + 30 * 60_000) {
      this.tell("race over");
      this.race = null;
    }
  }

  bytes(id: number, data: Buffer): boolean {
    const p = this.players.get(id);
    if (!p) return false;
    const kind = data[0], bad = () => ++p.bad < 100;
    if (kind === STATE) {
      if (data.length !== STATE_SIZE) return bad();
      const f = (o: number) => data.readFloatLE(o), all = [8, 12, 16, 28, 32, 36, 40].map(f);
      if (!all.every(Number.isFinite) || Math.abs(f(8)) > LAND || Math.abs(f(16)) > LAND || Math.abs(f(12)) > 2000 || Math.hypot(f(28), f(32), f(36)) > FASTEST) return bad();
      if (!this.allowed(p, "state", 40)) return true;
      [p.x, p.y, p.z, p.at] = [f(8), f(12), f(16), this.now()];
      data[3] = id; // who it is, whatever the sender wrote there
      for (const o of this.players.values()) if (o !== p) o.out.bytes(data);
    } else if (kind === TRAFFIC) {
      const n = data[1] ?? 0;
      if (n > MOST_CARS || data.length !== 8 + n * CAR_SIZE) return bad();
      for (let i = 0; i < n; i++) for (const o of [4, 8, 12]) if (!(Math.abs(data.readFloatLE(8 + i * CAR_SIZE + o)) < LAND)) return bad();
      if (!this.allowed(p, "traffic", 15)) return true;
      for (let i = 0; i < n; i++) if (Math.hypot(data.readFloatLE(12 + i * CAR_SIZE) - p.x, data.readFloatLE(20 + i * CAR_SIZE) - p.z) > OWN) return true; // nobody puts cars in front of somebody at the other end of the map
      data[3] = id;
      for (const o of this.players.values()) if (o !== p && Math.hypot(o.x - p.x, o.z - p.z) < NEAR) o.out.bytes(data);
    } else return bad();
    return true;
  }
}
