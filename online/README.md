# Neon Shuto online

Two programs, one build. `next` is the website with accounts, profiles and rankings (Next.js, Better Auth, one SQLite file). `live/server.ts` passes positions between the players on the road, five at most. The game's side is `../src/online.*`, `../src/together.cpp`, `../src/net.mm` and `../src/net_win.cpp`.

## On your own computer

    pnpm install && pnpm build
    cp -R public .next/standalone/ && cp -R .next/static .next/standalone/.next/
    BETTER_AUTH_SECRET=$(openssl rand -base64 32) BETTER_AUTH_URL=http://localhost:3000 HOSTNAME=127.0.0.1 DATA_DIR=$PWD/data node .next/standalone/server.js
    pnpm live

Then start the game with `NS_SERVER=http://localhost:3000 NS_LIVE=http://localhost:3001`, or put those two addresses, on one line, into `server.txt` next to the game's settings.

Checks: `pnpm typecheck && pnpm lint && pnpm test`. Five players at once, with the game's own network code: `tests/players.ts` and `../tests/online_test.cpp` (cmake target `online_test`); its `bots` mode puts four drivers around whoever is on the road.

## On a server

Needed: a Linux server with 2 GB of memory and Docker, and a domain whose A and AAAA records point to it. Ports 80 and 443 open, UDP not needed.

    cp .env.example .env      # and fill it in
    docker compose up -d --build

Caddy fetches the certificate. Players' data is in the volume `data`: `neon.db` and, in `backups/`, 14 daily copies and 14 from before updates. Those are on the same disk, so copy the folder to another place regularly. An update is `git pull` and the second command again; the database is brought up to date when the server starts, after a copy.

`OWNER` in `.env` is the username that may open `/stats`: downloads (read from GitHub once an hour) and the anonymous sums that the game sends. For everybody else that page does not exist.

For players to find the server, `Online::SERVER` in `../src/online.cpp` has to name it (`https://...`) in the version they download.

## What must stay true

- `lib/profile.ts` and `../src/profile.cpp` merge two profiles in exactly the same way; `tests/profiles/` is checked by both. Pieces of a road are kept per length of the road, so an update that makes a road longer or shorter loses nothing. New facts may only be of the kinds `sum`, `low`, `high` or `done`. Sums count per computer and only grow, best values keep the best, lines a program does not know are kept. That is why an old game cannot damage a newer profile.
- Steps in `lib/db.ts` are only ever added at the end.
- `PROTOCOL` in `lib/game.ts` and `src/online.h` changes together, when old games can no longer drive with new ones.
- The game computes its own times and scores. The server refuses what cannot be true (faster than possible, longer than the run lasted), but a determined cheater can still lie within that.
