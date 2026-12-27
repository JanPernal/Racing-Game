// The live connection between players: node live/server.ts. Accounts belong to the website; this process only asks it who somebody is.
import { createServer } from "node:http";
import { WebSocketServer, type WebSocket } from "ws";
import { PROTOCOL } from "../lib/game.ts";
import { Room, type Who } from "./room.ts";

const PORT = Number(process.env.LIVE_PORT ?? 3001), WEB = process.env.WEB_URL ?? "http://127.0.0.1:3000", MAX = Number(process.env.MAX_PLAYERS ?? 5);
const room = new Room(MAX);
const http = createServer((request, response) => {
  if (request.url === "/status") {
    response.writeHead(200, { "content-type": "application/json", "cache-control": "no-store" });
    response.end(JSON.stringify({ players: room.names(), max: MAX }));
  } else response.writeHead(404).end();
});
const sockets = new WebSocketServer({ noServer: true, maxPayload: 4096, perMessageDeflate: false });

async function who(authorization: string): Promise<Who | null> {
  const r = await fetch(`${WEB}/api/game/me`, { headers: { authorization }, signal: AbortSignal.timeout(5000) });
  if (!r.ok && r.status !== 401) throw new Error(`website: ${r.status}`); // busy or restarting, says nothing about the player
  const [word, user, name, level] = (await r.text()).trim().split(" ");
  return r.ok && word === "me" && user && name ? { user, name, level: Number(level) || 1 } : null;
}

const knocking = new Map<string, number>(); // sign-ins being checked, by address
http.on("upgrade", (request, socket, head) => {
  const refuse = (status: string) => {
    socket.write(`HTTP/1.1 ${status}\r\nConnection: close\r\nContent-Length: 0\r\n\r\n`);
    socket.destroy();
  };
  const nothing = () => socket.destroy();
  socket.on("error", nothing);
  if (request.url !== "/live" || request.headers.origin) return refuse("403 Forbidden"); // browsers always send an origin, the game never does
  if (Number(request.headers["x-neon-protocol"]) !== PROTOCOL) return refuse("426 Upgrade Required");
  const authorization = request.headers.authorization;
  if (!authorization || !/^Bearer [\w.%+=/-]{20,200}$/.test(authorization)) return refuse("401 Unauthorized");
  const from = String(request.headers["x-real-ip"] ?? request.socket.remoteAddress), mine = knocking.get(from) ?? 0;
  if (mine >= MAX || knocking.size >= 200) return refuse("503 Service Unavailable"); // one address cannot keep the others out
  knocking.set(from, mine + 1);
  who(authorization)
    .then((player) => {
      if (!player) return refuse("401 Unauthorized");
      if (socket.destroyed) return;
      socket.off("error", nothing);
      sockets.handleUpgrade(request, socket, head, (ws) => welcome(ws, player, authorization));
    })
    .catch(() => refuse("503 Service Unavailable"))
    .finally(() => {
      const n = (knocking.get(from) ?? 1) - 1;
      if (n > 0) knocking.set(from, n);
      else knocking.delete(from);
    });
});

const alive = new WeakSet<WebSocket>(), seats = new Map<number, { ws: WebSocket; authorization: string }>();
function welcome(ws: WebSocket, player: Who, authorization: string): void {
  ws.on("error", () => ws.terminate());
  const quick = () => ws.readyState === ws.OPEN && ws.bufferedAmount < 64 * 1024; // positions that wait in a queue are old: a slow line rather misses some
  let here = true; // false as soon as the same player is connected a second time: the number may then belong to the new connection
  const id = room.join(player, {
    text: (line) => {
      if (ws.readyState === ws.OPEN) ws.send(line);
    },
    bytes: (data) => {
      if (quick()) ws.send(data);
    },
    close: () => {
      here = false;
      ws.close(4001, "elsewhere");
    },
  });
  if (id === null) return ws.close(4003, "full");
  seats.set(id, { ws, authorization });
  alive.add(ws);
  ws.on("pong", () => alive.add(ws));
  ws.on("message", (data, binary) => {
    if (!here) return;
    const b = Array.isArray(data) ? Buffer.concat(data) : Buffer.isBuffer(data) ? data : Buffer.from(data);
    if (!(binary ? room.bytes(id, b) : room.text(id, b.toString("utf8")))) ws.close(4000, "bad message");
  });
  ws.on("close", () => {
    if (!here) return;
    seats.delete(id);
    room.leave(id);
  });
}
const beat = setInterval(() => {
  for (const ws of sockets.clients) {
    if (!alive.has(ws)) ws.terminate();
    alive.delete(ws);
    ws.ping();
  }
  for (const id of room.idle()) seats.get(id)?.ws.close(4002, "idle");
}, 10_000);
// Whoever has signed out, changed the password or deleted the account leaves the road as well. An answer that does not come changes nothing.
const check = setInterval(() => {
  for (const { ws, authorization } of seats.values())
    who(authorization)
      .then((player) => player || ws.close(4004, "signed out"))
      .catch(() => undefined);
}, 60_000);
const clock = setInterval(() => room.tick(), 200);
http.listen(PORT, process.env.LIVE_HOST ?? "127.0.0.1", () => console.info(`live on ${PORT}, room for ${MAX}`));

for (const s of ["SIGINT", "SIGTERM"] as const)
  process.on(s, () => {
    clearInterval(beat);
    clearInterval(check);
    clearInterval(clock);
    for (const ws of sockets.clients) ws.close(1001, "restart");
    http.close(() => process.exit(0));
    setTimeout(() => process.exit(0), 2000).unref();
  });
