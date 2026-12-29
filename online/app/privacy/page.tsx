import type { Metadata } from "next";
import type { ReactNode } from "react";
import { REPO } from "@/components/site";
import { link, Page } from "@/components/ui";

export const metadata: Metadata = { title: "Privacy" };

const Part = ({ title, children }: { title: string; children: ReactNode }) => (
  <section className="space-y-2">
    <h2 className="heading text-2xl">{title}</h2>
    {children}
  </section>
);

export default function Privacy() {
  return (
    <Page title="Privacy">
      <div className="max-w-prose space-y-8 text-dim [&_h2]:text-white">
        <p>Whoever runs this server is responsible for the data on it.</p>
        <Part title="What is stored">
          <ul className="list-disc space-y-1 pl-5">
            <li>Your username and email address.</li>
            <li>Your password only as a scrypt hash with its own salt, never the password itself.</li>
            <li>Each sign-in (session), with the IP address and the name of the browser or program.</li>
            <li>Your profile (experience, distance, roads found, achievements and the like) and your results in the rankings.</li>
            <li>For a short time: codes for signing in a game, links for a new password, and counts of attempts per IP address that stop guessing.</li>
          </ul>
        </Part>
        <Part title="Why">
          <p>To sign you in, keep your progress, show the rankings and protect accounts. The email address is only used to send you a link for a new password. If the server is set up to send mail, the address and that message go through the mail service Resend.</p>
        </Part>
        <Part title="What others see">
          <p>Your username, picture, banner, level, profile and ranking results are public. While you drive online, other players see your name, picture, banner, level, car and position (on their map too), and this site shows your name as being on the road. Your email address is never shown.</p>
        </Part>
        <Part title="How long">
          <p>A sign-in lasts up to 60 days without use. The account and its data stay until you delete them. The server keeps the last 14 daily backup copies of its database, and the last 14 copies made before an update. Deleted data stays in a copy until newer copies replace it, for daily copies after about 14 days of running.</p>
        </Part>
        <Part title="Anonymous statistics">
          <p>To see how much the game is used, it sends sums to this server: that it was started (and whether for the first time ever, that day, week or month), whether it had closed normally before, the modes chosen, races finished, and minutes driven by car, graphics level and smoothness, with the version of the game and Windows or Mac. No name, no account, no number for you or your computer. The server only adds them to the totals of the day for each version and system. The totals say nothing about who was playing, and they are kept.</p>
          <p>As with every connection the server sees your IP address. For this it is only used to limit how often one address may send, is held in memory for an hour at most and is not stored with the numbers.</p>
          <p>Switch it off in the game: Settings, Display, Anonymous statistics. The game then sends none of this. The first time you play, it waits a minute before it sends anything.</p>
        </Part>
        <Part title="No tracking">
          <p>No trackers, no ads, no outside statistics services. One cookie keeps you signed in, and it is only set when you sign in.</p>
        </Part>
        <Part title="Deleting and asking">
          <p>Delete your account on the account page. That removes the account, profile and results at once.</p>
          <p>Questions go to <a className={link} href={`${REPO}/discussions`}>GitHub Discussions</a>. They are public, so do not write anything personal there.</p>
        </Part>
      </div>
    </Page>
  );
}
