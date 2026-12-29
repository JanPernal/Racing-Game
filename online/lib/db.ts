import "server-only";
import { existsSync, mkdirSync, readdirSync, rmSync, statSync } from "node:fs";
import path from "node:path";
import { DatabaseSync } from "node:sqlite";

// One file on the server's disk. Better Auth keeps its own tables in it (user, session, account, ...), the game's are below.
// Steps are only ever added at the end: a database of any age is brought up to date when the server starts, after a backup.
const STEPS = [
  `CREATE TABLE profile (user_id TEXT PRIMARY KEY REFERENCES user(id) ON DELETE CASCADE, text TEXT NOT NULL, xp REAL NOT NULL, synced INTEGER NOT NULL) STRICT;
   CREATE INDEX profile_xp ON profile(xp DESC);
   CREATE TABLE run (id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES user(id) ON DELETE CASCADE, board TEXT NOT NULL, started INTEGER NOT NULL) STRICT;
   CREATE INDEX run_started ON run(started);
   CREATE TABLE best (user_id TEXT NOT NULL REFERENCES user(id) ON DELETE CASCADE, board TEXT NOT NULL, value REAL NOT NULL, car INTEGER NOT NULL, at INTEGER NOT NULL, PRIMARY KEY (user_id, board)) STRICT, WITHOUT ROWID;
   CREATE INDEX best_board ON best(board, value);`,
  `ALTER TABLE profile ADD COLUMN room REAL NOT NULL DEFAULT 2000;`, // experience that may still be added at once
  `CREATE TABLE stat (day TEXT NOT NULL, version TEXT NOT NULL, system TEXT NOT NULL, name TEXT NOT NULL, value INTEGER NOT NULL, PRIMARY KEY (day, version, system, name)) STRICT, WITHOUT ROWID;
   CREATE TABLE download (day TEXT NOT NULL, release TEXT NOT NULL, file TEXT NOT NULL, total INTEGER NOT NULL, PRIMARY KEY (day, release, file)) STRICT, WITHOUT ROWID;`, // anonymous sums, see stats.ts
];

const folder = path.resolve(/*turbopackIgnore: true*/ process.env.DATA_DIR ?? "data");
declare global {
  var neonDb: DatabaseSync | undefined; // one connection, also when the development server reloads this file
}
function open(): DatabaseSync {
  mkdirSync(folder, { recursive: true, mode: 0o700 });
  const db = new DatabaseSync(path.join(folder, "neon.db"), { timeout: 5000 });
  db.exec("PRAGMA journal_mode = WAL; PRAGMA synchronous = NORMAL; PRAGMA foreign_keys = ON;");
  return db;
}
export const db = (globalThis.neonDb ??= open());

export function transaction<T>(work: () => T): T {
  db.exec("BEGIN IMMEDIATE");
  try {
    const r = work();
    db.exec("COMMIT");
    return r;
  } catch (e) {
    db.exec("ROLLBACK");
    throw e;
  }
}

const done = () => Number(db.prepare("PRAGMA user_version").get()?.user_version ?? 0);
export const outdated = () => done() < STEPS.length;
/** Before anything is changed: an old server must not touch a newer database. */
export function refuseNewer(): void {
  if (done() > STEPS.length) throw new Error("This database was written by a newer version of the server.");
}
export function migrate(): void {
  for (let i = done(); i < STEPS.length; i++)
    transaction(() => {
      db.exec(STEPS[i] ?? "");
      db.exec(`PRAGMA user_version = ${i + 1}`);
    });
}

/** A whole, consistent copy while the server runs; the newest 14 stay. Without the sign-ins: whoever finds a copy cannot use them, and after going back to one everybody signs in again. */
export function backup(why: "daily" | "update"): void {
  const to = path.join(folder, "backups");
  mkdirSync(to, { recursive: true, mode: 0o700 });
  const file = path.join(to, `${new Date().toISOString().replace(/[:.]/g, "-")}-${why}.db`);
  db.prepare("VACUUM INTO ?").run(file);
  const copy = new DatabaseSync(file);
  copy.exec("PRAGMA secure_delete = ON");
  for (const t of ["session", "verification", "deviceCode"]) if (copy.prepare("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?").get(t)) copy.exec(`DELETE FROM ${t}`);
  copy.close();
  const old = readdirSync(to).filter((f) => f.endsWith(`-${why}.db`)).sort().slice(0, -14);
  for (const f of old) rmSync(path.join(to, f));
}
/** Hours since the last daily copy. */
export function backupAge(): number {
  const to = path.join(folder, "backups");
  if (!existsSync(to)) return Infinity;
  return Math.min(Infinity, ...readdirSync(to).filter((f) => f.endsWith("-daily.db")).map((f) => (Date.now() - statSync(path.join(to, f)).mtimeMs) / 3600e3));
}
