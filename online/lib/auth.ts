import "server-only";
import { betterAuth } from "better-auth";
import { APIError } from "better-auth/api";
import { nextCookies } from "better-auth/next-js";
import { bearer, deviceAuthorization, username } from "better-auth/plugins";
import { db } from "./db";
import { sendMail } from "./mail";

const url = process.env.BETTER_AUTH_URL ?? "http://localhost:3000";
const production = process.env.NODE_ENV === "production" && process.env.NEXT_PHASE !== "phase-production-build";
if (production && (process.env.BETTER_AUTH_SECRET ?? "").length < 32) throw new Error("Set BETTER_AUTH_SECRET to at least 32 random characters: openssl rand -base64 32");

/** The display name may only differ from the username in capitals, otherwise somebody could pose as another player. */
export const shown = (username: string, display: unknown) => (typeof display === "string" && display.toLowerCase() === username ? display : username);
export const GAME = "neon-shuto-game"; // the only program that may ask for a sign-in with a code
export const auth = betterAuth({
  baseURL: url,
  secret: process.env.BETTER_AUTH_SECRET,
  database: db,
  telemetry: { enabled: false },
  // Passwords are hashed with scrypt and a salt of their own; that is Better Auth's default. The server never stores or logs them.
  emailAndPassword: {
    enabled: true,
    minPasswordLength: 10,
    maxPasswordLength: 128,
    revokeSessionsOnPasswordReset: true,
    resetPasswordTokenExpiresIn: 3600,
    sendResetPassword: async ({ user, url: link }) => void sendMail(user.email, "Neon Shuto: a new password", `Somebody, hopefully you, asked for a new password for your Neon Shuto account.\n\nChoose it here within one hour:\n${link}\n\nIf it was not you, ignore this message. Your password stays as it is.`).catch(() => console.error("mail could not be sent")), // nobody waits for it: the time it takes would tell that the address has an account
  },
  session: { expiresIn: 60 * 60 * 24 * 60, updateAge: 60 * 60 * 24, freshAge: 0 },
  verification: { storeIdentifier: "hashed" },
  user: { deleteUser: { enabled: true } },
  databaseHooks: {
    user: {
      create: {
        before: async (user) => {
          if (typeof user.username !== "string" || !user.username) throw new APIError("BAD_REQUEST", { message: "Choose a username" });
          return { data: { ...user, name: user.username, displayUsername: shown(user.username, user.displayUsername), image: null } }; // nothing else about a player is kept
        },
      },
    },
  },
  // The counters are in the database, so restarting the server does not reset them.
  rateLimit: {
    enabled: process.env.RATE_LIMIT !== "off",
    storage: "database",
    window: 60,
    max: 100,
    customRules: { "/sign-in/*": { window: 60, max: 6 }, "/sign-up/*": { window: 3600, max: 10 }, "/request-password-reset": { window: 3600, max: 5 }, "/device/code": { window: 60, max: 6 }, "/device/token": { window: 60, max: 30 }, "/device": { window: 60, max: 20 }, "/device/approve": { window: 60, max: 10 }, "/is-username-available": { window: 60, max: 20 } },
  },
  advanced: { ipAddress: { ipAddressHeaders: ["x-real-ip"] }, useSecureCookies: url.startsWith("https://") }, // the proxy in front sets x-real-ip and throws away what the visitor sent
  plugins: [
    username({ minUsernameLength: 3, maxUsernameLength: 16, usernameValidator: (n) => /^[a-zA-Z0-9_]+$/.test(n) }),
    bearer(),
    deviceAuthorization({ verificationUri: "/device", expiresIn: "10m", interval: "3s", validateClient: (id) => id === GAME }),
    nextCookies(),
  ],
});
export type User = typeof auth.$Infer.Session.user;
