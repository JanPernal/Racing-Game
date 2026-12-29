import "server-only";
import { getMigrations } from "better-auth/db/migration";
import { auth } from "./auth";
import { backup, backupAge, db, migrate, outdated, refuseNewer } from "./db";
import { noteDownloads } from "./stats";

/** Brings the database up to date before the first request, with a copy of the old one kept aside. */
export async function prepare(): Promise<void> {
  refuseNewer();
  const accounts = await getMigrations(auth.options);
  const used = db.prepare("SELECT 1 FROM sqlite_master WHERE type = 'table' LIMIT 1").get() !== undefined;
  if (used && (outdated() || accounts.toBeCreated.length > 0 || accounts.toBeAdded.length > 0)) backup("update");
  await accounts.runMigrations();
  migrate();
  // Looks every hour, so that a server which is restarted every day makes its copies too.
  const care = () => {
    if (process.env.OWNER) noteDownloads().catch((e: unknown) => console.error("downloads not counted:", e instanceof Error ? e.message : e));
    try {
      if (backupAge() < 23.5) return;
      backup("daily");
      db.prepare("DELETE FROM run WHERE started < ?").run(Date.now() - 24 * 3600e3);
    } catch (e) {
      console.error("backup failed", e);
    }
  };
  care();
  setInterval(care, 3600e3).unref();
}
