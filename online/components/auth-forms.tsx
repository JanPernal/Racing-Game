"use client";
// method="post" everywhere: a form sent before the script has loaded must not put a password into the address.
import Link from "next/link";
import { useState } from "react";
import { authClient, field, problem, useSend } from "./auth-client";
import { USERNAME } from "./site";
import { Alert, Field, link, primary } from "./ui";

const nextQuery = (next: string) => (next === "/account" ? "" : `?next=${encodeURIComponent(next)}`);

export function SignUpForm({ next }: { next: string }) {
  const form = useSend(async (data) => {
    const username = field(data, "username");
    if (!USERNAME.test(username)) return "A username has 3 to 16 letters, digits or _.";
    const { error } = await authClient.signUp.email({ username, name: username, email: field(data, "email"), password: field(data, "password") });
    if (error) return problem(error);
    window.location.assign(next); // a whole new page, so that the server sees the cookie
    return "";
  });
  return (
    <form method="post" onSubmit={form.onSubmit} className="space-y-4">
      <Field label="Username" name="username" autoComplete="username" autoCapitalize="none" spellCheck={false} required minLength={3} maxLength={16} pattern="[a-zA-Z0-9_]+" hint="3 to 16 letters, digits or _. Other players see it." />
      <Field label="Email" name="email" type="email" autoComplete="email" required hint="Only used to send you a link if you need a new password." />
      <Field label="Password" name="password" type="password" autoComplete="new-password" required minLength={10} maxLength={128} hint="At least 10 characters." />
      <Alert>{form.error}</Alert>
      <button className={`${primary} w-full`} disabled={form.busy}>{form.busy ? "Creating account" : "Create account"}</button>
      <p className="text-dim">
        Already have one? <Link className={link} href={`/login${nextQuery(next)}`}>Sign in</Link>. What we keep is on the <Link className={link} href="/privacy">privacy page</Link>.
      </p>
    </form>
  );
}

export function LoginForm({ next }: { next: string }) {
  const form = useSend(async (data) => {
    const who = field(data, "who").trim(), password = field(data, "password");
    const { error } = who.includes("@") ? await authClient.signIn.email({ email: who, password }) : await authClient.signIn.username({ username: who, password });
    if (error) return problem(error);
    window.location.assign(next);
    return "";
  });
  return (
    <form method="post" onSubmit={form.onSubmit} className="space-y-4">
      <Field label="Username or email" name="who" autoComplete="username" autoCapitalize="none" spellCheck={false} required />
      <Field label="Password" name="password" type="password" autoComplete="current-password" required maxLength={128} />
      <Alert>{form.error}</Alert>
      <button className={`${primary} w-full`} disabled={form.busy}>{form.busy ? "Signing in" : "Sign in"}</button>
      <p className="text-dim">
        <Link className={link} href="/forgot">Forgot your password?</Link>
      </p>
      <p className="text-dim">
        New here? <Link className={link} href={`/signup${nextQuery(next)}`}>Create an account</Link>.
      </p>
    </form>
  );
}

export function ForgotForm() {
  const [sent, setSent] = useState(false);
  const form = useSend(async (data) => {
    const { error } = await authClient.requestPasswordReset({ email: field(data, "email"), redirectTo: "/reset" });
    if (error) return problem(error);
    setSent(true);
    return "";
  });
  if (sent) return <Alert good>If an account uses that address, a link is on its way. It works for one hour.</Alert>;
  return (
    <form method="post" onSubmit={form.onSubmit} className="space-y-4">
      <Field label="Email" name="email" type="email" autoComplete="email" required />
      <Alert>{form.error}</Alert>
      <button className={`${primary} w-full`} disabled={form.busy}>{form.busy ? "Sending" : "Send the link"}</button>
    </form>
  );
}

export function ResetForm({ token }: { token: string }) {
  const [done, setDone] = useState(false);
  const form = useSend(async (data) => {
    const { error } = await authClient.resetPassword({ token, newPassword: field(data, "password") });
    if (error) return problem(error);
    setDone(true);
    return "";
  });
  if (done)
    return (
      <div className="space-y-4">
        <Alert good>Your password is changed. All games and browsers have been signed out.</Alert>
        <Link className={primary} href="/login">Sign in</Link>
      </div>
    );
  return (
    <form method="post" onSubmit={form.onSubmit} className="space-y-4">
      <Field label="New password" name="password" type="password" autoComplete="new-password" required minLength={10} maxLength={128} hint="At least 10 characters." />
      <Alert>{form.error}</Alert>
      <button className={`${primary} w-full`} disabled={form.busy}>{form.busy ? "Saving" : "Save new password"}</button>
    </form>
  );
}
