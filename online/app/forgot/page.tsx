import type { Metadata } from "next";
import { ForgotForm } from "@/components/auth-forms";
import { Page } from "@/components/ui";

export const metadata: Metadata = { title: "Forgot password" };

export default function Forgot() {
  return (
    <Page title="New password" narrow>
      <p className="mb-4 text-dim">Enter the email address of your account.</p>
      <ForgotForm />
    </Page>
  );
}
