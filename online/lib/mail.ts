import "server-only";

// Without a mail provider the message goes to the server's log, where whoever runs the server can pass the link on.
export async function sendMail(to: string, subject: string, text: string): Promise<void> {
  const key = process.env.RESEND_API_KEY, from = process.env.MAIL_FROM;
  if (!key || !from) {
    console.info(`[mail not set up] ${subject}\n${text}`);
    return;
  }
  const r = await fetch("https://api.resend.com/emails", { method: "POST", headers: { authorization: `Bearer ${key}`, "content-type": "application/json" }, body: JSON.stringify({ from, to, subject, text }) });
  if (!r.ok) console.error(`mail refused: ${r.status}`);
}
