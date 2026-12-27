// Makes players for tests/online_test.cpp on a server on this computer: node tests/players.ts <folder> <how many>. Each gets a folder with the file that the game keeps its sign-in in.
import { randomBytes } from "node:crypto";
import { mkdirSync, writeFileSync } from "node:fs";

const [folder, many] = [process.argv[2], Number(process.argv[3] ?? 6)], web = process.env.NS_SERVER ?? "http://localhost:3000";
if (!folder || !web.startsWith("http://localhost:")) throw new Error("node tests/players.ts <folder> <how many>, with a server on localhost");
for (let k = 0; k < many; k++) {
  const username = `Test_${randomBytes(3).toString("hex")}`;
  const r = await fetch(`${web}/api/auth/sign-up/email`, { method: "POST", headers: { "content-type": "application/json", origin: web }, body: JSON.stringify({ email: `${username.toLowerCase()}@example.com`, password: randomBytes(16).toString("hex"), name: username, username }) });
  const token = r.headers.get("set-auth-token"), { user } = (await r.json()) as { user?: { id: string } };
  if (!r.ok || !token || !user) throw new Error(`sign-up: ${r.status}`);
  mkdirSync(`${folder}/${k}`, { recursive: true });
  writeFileSync(`${folder}/${k}/account`, `${token} ${user.id} ${username} ${web}\n`, { mode: 0o600 });
}
