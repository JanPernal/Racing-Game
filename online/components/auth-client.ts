"use client";
import { deviceAuthorizationClient, usernameClient } from "better-auth/client/plugins";
import { createAuthClient } from "better-auth/react";
import { useState, useTransition, type FormEvent } from "react";

// Signing in, signing up and approving a game go through /api/auth, where Better Auth counts the attempts.
export const authClient = createAuthClient({ plugins: [usernameClient(), deviceAuthorizationClient()] });

export const OFFLINE = "Could not reach the server. Check your connection and try again.";
export const problem = (error: { status: number; message?: string }): string =>
  error.status === 429 ? "Too many attempts. Wait a little and try again." : error.message || "That did not work. Please try again.";

/** A form that calls the auth client. `send` returns what to tell the player if it failed. */
export function useSend(send: (data: FormData) => Promise<string>) {
  const [error, setError] = useState("");
  const [busy, start] = useTransition();
  // Not a form action: React would empty the fields afterwards, also after a mistake.
  const onSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    setError("");
    start(async () => setError(await send(data).catch(() => OFFLINE)));
  };
  return { error, busy, onSubmit };
}
export const field = (data: FormData, name: string) => String(data.get(name) ?? "");
