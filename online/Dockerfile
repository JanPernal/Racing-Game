# Two small programs from one build: the website with the accounts, and the live connection between players.
FROM node:24-slim AS build
WORKDIR /app
RUN corepack enable
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY . .
RUN pnpm build && cp -rL node_modules/ws /ws

FROM node:24-slim AS web
WORKDIR /app
ENV NODE_ENV=production PORT=3000 HOSTNAME=0.0.0.0 DATA_DIR=/data NEXT_TELEMETRY_DISABLED=1
COPY --from=build --chown=node:node /app/.next/standalone ./
COPY --from=build --chown=node:node /app/.next/static ./.next/static
COPY --from=build --chown=node:node /app/public ./public
RUN mkdir /data && chown node:node /data && chmod 700 /data
USER node
CMD ["node", "server.js"]

FROM node:24-slim AS live
WORKDIR /app
ENV NODE_ENV=production LIVE_HOST=0.0.0.0 WEB_URL=http://web:3000
COPY package.json ./
COPY lib/game.ts ./lib/
COPY live ./live
COPY --from=build /ws ./node_modules/ws
USER node
CMD ["node", "live/server.ts"]
