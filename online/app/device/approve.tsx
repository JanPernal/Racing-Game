"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { authClient, OFFLINE, problem } from "@/components/auth-client";
import { Alert, link, primary, secondary } from "@/components/ui";

type State = "checking" | "ask" | "approved" | "denied" | "expired" | "unknown" | "taken" | "failed";
const SAYS: Record<Exclude<State, "checking" | "ask" | "failed">, string> = {
  approved: "Approved. Go back to your game, it signs in by itself within a few seconds.",
  denied: "Denied. That game has not been signed in.",
  expired: "This code has expired. Ask for a new one in your game.",
  unknown: "This code is not known. It may have been used already or mistyped. Ask for a new one in your game.",
  taken: "This code cannot be approved from your account. Ask for a new one in your game.",
};

export function Approve({ code, game, name }: { code: string; game: string; name: string }) {
  const [state, setState] = useState<State>("checking");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Asking for the code while signed in reserves it for this account. Only then can it be approved or denied.
  useEffect(() => {
    let gone = false;
    authClient
      .device({ query: { user_code: code } })
      .then(({ data, error: failed }) => {
        if (gone) return;
        if (failed) {
          const kind = String("error" in failed ? failed.error : ""); // also "expired_token", which the types leave out
          setError(problem(failed));
          setState(kind === "expired_token" ? "expired" : kind === "invalid_request" ? "unknown" : "failed");
        } else if (data.status !== "pending") setState(data.status === "approved" ? "approved" : "denied");
        else setState("client_id" in data && data.client_id === game ? "ask" : "taken");
      })
      .catch(() => {
        if (gone) return;
        setError(OFFLINE);
        setState("failed");
      });
    return () => {
      gone = true;
    };
  }, [code, game]);

  const decide = async (yes: boolean) => {
    setBusy(true);
    setError("");
    try {
      const { error: failed } = await (yes ? authClient.device.approve : authClient.device.deny)({ userCode: code });
      if (failed) setError("error" in failed && failed.error === "expired_token" ? SAYS.expired : problem(failed));
      else setState(yes ? "approved" : "denied");
    } catch {
      setError(OFFLINE);
    }
    setBusy(false);
  };

  return (
    <div className="space-y-4">
      <p className="heading border border-white/25 bg-panel py-4 text-center text-5xl tracking-widest">
        {code.slice(0, 4)}-{code.slice(4)}
      </p>
      <div aria-live="polite" className="space-y-4">
        {state === "checking" && <p className="text-dim">Checking the code</p>}
        {state === "ask" && (
          <>
            <p>Approve only if exactly this code is on your own game screen right now.</p>
            <p className="text-dim">Approving signs that game in to your account, {name}. If somebody sent you this link or code, deny it.</p>
            <Alert>{error}</Alert>
            <div className="flex flex-wrap gap-3">
              <button type="button" className={primary} disabled={busy} onClick={() => decide(true)}>Approve</button>
              <button type="button" className={secondary} disabled={busy} onClick={() => decide(false)}>Deny</button>
            </div>
          </>
        )}
        {state === "failed" && <Alert>{error}</Alert>}
        {state !== "checking" && state !== "ask" && state !== "failed" && <Alert good={state === "approved" || state === "denied"}>{SAYS[state]}</Alert>}
        {state !== "checking" && state !== "ask" && (
          <p>
            <Link className={link} href="/device">Enter another code</Link>
          </p>
        )}
      </div>
    </div>
  );
}
