"use client";
import { useActionState } from "react";
import { Alert, Field, primary, secondary } from "@/components/ui";
import { changePassword, deleteAccount } from "./actions";

export function PasswordForm({ changed }: { changed: boolean }) {
  const [result, action, busy] = useActionState(changePassword, null);
  return (
    <form action={action} className="max-w-md space-y-4">
      <Field label="Current password" name="current" type="password" autoComplete="current-password" required maxLength={128} />
      <Field label="New password" name="new" type="password" autoComplete="new-password" required minLength={10} maxLength={128} hint="At least 10 characters." />
      <Alert>{result?.message}</Alert>
      {changed && !result && <Alert good>Password changed. All other games and browsers have been signed out.</Alert>}
      <button className={secondary} disabled={busy}>{busy ? "Saving" : "Change password"}</button>
    </form>
  );
}

export function DeleteForm() {
  const [result, action, busy] = useActionState(deleteAccount, null);
  return (
    <form action={action} className="max-w-md space-y-4">
      <Field label="Your password" name="password" type="password" autoComplete="current-password" required maxLength={128} />
      <Field label="Type DELETE to confirm" name="confirm" autoComplete="off" autoCapitalize="characters" required pattern="DELETE" />
      <Alert>{result?.message}</Alert>
      <button className={primary} disabled={busy}>{busy ? "Deleting" : "Delete my account"}</button>
    </form>
  );
}
