import Link from "next/link";
import { connection } from "next/server";
import { DOWNLOAD, one, REPO } from "@/components/site";
import { Alert, link, Picture, primary, secondary } from "@/components/ui";
import { BOARDS, formatValue, type Board } from "@/lib/game";
import { ranking } from "@/lib/players";

/** null: the live server does not answer, so nobody can drive together right now. */
async function online(): Promise<{ players: string[]; max: number } | null> {
  try {
    const r = await fetch(`${process.env.LIVE_URL ?? "http://127.0.0.1:3001"}/status`, { cache: "no-store", signal: AbortSignal.timeout(1500) });
    const body: unknown = r.ok ? await r.json() : null;
    if (!body || typeof body !== "object" || !("players" in body) || !("max" in body) || !Array.isArray(body.players) || typeof body.max !== "number") return null;
    return { players: body.players.filter((p): p is string => typeof p === "string"), max: body.max };
  } catch {
    return null;
  }
}

const PICTURES = [
  ["race", "A race on the Shuto Ring expressway"],
  ["mountains", "A mountain village in the evening sun"],
  ["cockpit", "The view from the driver's seat in the rain"],
  ["snow", "The snowy High Pass"],
  ["beach", "The beach road after sunset"],
] as const;
const ONLINE = [
  ["Accounts", "One name for the game and this site. Your progress is kept with it."],
  ["Rankings", "Race times, traffic attack and experience, with the car each result was driven in."],
  ["Driving together", "Up to 5 players on the same roads."],
  ["Traffic attack", "Pass close, bank your points and put your best run on the board."],
  ["Discovery map", "Every road you drive counts towards your map, your achievements and your level."],
] as const;

export default async function Home({ searchParams }: { searchParams: Promise<{ deleted?: string | string[] }> }) {
  await connection();
  const deleted = one((await searchParams).deleted) === "1", live = await online();
  return (
    <>
      <section className="relative isolate flex min-h-[30rem] items-end sm:min-h-[36rem]">
        <Picture src="/city.jpg" alt="A blue sports car on a wet neon street at night" width={1920} height={1080} preload className="absolute inset-0 -z-10 h-full w-full object-cover" />
        <div className="absolute inset-0 -z-10 bg-linear-to-t from-bg via-bg/55 to-transparent" />
        <div className="mx-auto w-full max-w-5xl px-4 py-10 sm:px-6">
          <h1 className="heading text-6xl leading-none sm:text-8xl">Neon Shuto</h1>
          <p className="mt-3 max-w-xl text-lg">Free open-world street racing in Japan, for Windows and Mac. From a neon city through fishing villages and forest temples to a snowy mountain pass. Now in open beta.</p>
          <div className="mt-6 flex flex-wrap gap-3">
            <a className={primary} href={DOWNLOAD.windows}>Download for Windows</a>
            <a className={secondary} href={DOWNLOAD.mac}>Download for Mac</a>
          </div>
        </div>
      </section>

      <div className="mx-auto w-full max-w-5xl space-y-14 px-4 py-12 sm:px-6">
        {deleted && <Alert good>Your account has been deleted.</Alert>}

        <section aria-labelledby="needs">
          <h2 id="needs" className="heading mb-4 text-3xl">What you need</h2>
          <dl className="grid gap-6 sm:grid-cols-2">
            <div>
              <dt className="heading text-xl">Windows</dt>
              <dd className="text-dim">64-bit Windows 10 (1903 or newer) or 11, 8 GB of memory. For ray tracing: NVIDIA RTX, AMD RX 6000, Intel Arc or newer. Other cards get a simpler picture.</dd>
            </div>
            <div>
              <dt className="heading text-xl">Mac</dt>
              <dd className="text-dim">Apple silicon (M1 or newer, M3 or newer recommended), macOS 15 or later.</dd>
            </div>
          </dl>
          <p className="mt-4 text-dim">The game is not signed with a paid developer certificate, so your system warns you the first time. <a className={link} href={`${REPO}#download-and-play`}>How to start it anyway</a>.</p>
        </section>

        <section aria-label="Pictures from the game" className="grid gap-3 sm:grid-cols-2">
          {PICTURES.map(([file, alt], i) => (
            <Picture key={file} src={`/${file}.jpg`} alt={alt} width={1280} height={720} className={`h-auto w-full ${i === 0 ? "sm:col-span-2" : ""}`} />
          ))}
        </section>

        <section aria-labelledby="online">
          <h2 id="online" className="heading mb-4 text-3xl">What online adds</h2>
          <dl className="grid gap-x-6 gap-y-4 sm:grid-cols-2 lg:grid-cols-3">
            {ONLINE.map(([title, text]) => (
              <div key={title} className="border-t border-white/15 pt-3">
                <dt className="heading text-xl">{title}</dt>
                <dd className="text-dim">{text}</dd>
              </div>
            ))}
          </dl>
          <p className="mt-5">
            <Link className={link} href="/signup">Create a free account</Link>
          </p>
        </section>

        <section aria-labelledby="now">
          <h2 id="now" className="heading mb-3 text-3xl">On the road now</h2>
          {!live ? (
            <p className="text-dim">Online play is not running at the moment.</p>
          ) : live.players.length === 0 ? (
            <p className="text-dim">Nobody is driving online right now. There is room for {live.max}.</p>
          ) : (
            <>
              <p className="mb-2 text-dim">{live.players.length} of {live.max} places taken.</p>
              <ul className="flex flex-wrap gap-x-5 gap-y-2">
                {live.players.map((p) => (
                  <li key={p}>
                    <Link className={link} href={`/players/${p}`}>{p}</Link>
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>

        <section aria-labelledby="best">
          <h2 id="best" className="heading mb-4 text-3xl">Rankings</h2>
          <div className="grid gap-6 sm:grid-cols-2">
            {(Object.keys(BOARDS) as Board[]).map((board) => {
              const top = ranking(board, 3);
              return (
                <div key={board} className="border-t border-white/15 pt-3">
                  <h3 className="heading text-xl">
                    <Link className="hover:text-accent" href={`/rankings?board=${board}`}>{BOARDS[board].name}</Link>
                  </h3>
                  {top.length === 0 ? (
                    <p className="text-dim">No results yet.</p>
                  ) : (
                    <ol>
                      {top.map((p) => (
                        <li key={p.name} className="flex justify-between gap-3 py-1">
                          <span className="min-w-0 truncate">
                            {p.rank}. <Link className={link} href={`/players/${p.name}`}>{p.name}</Link>
                          </span>
                          <span className="tabular-nums">{formatValue(board, p.value)}</span>
                        </li>
                      ))}
                    </ol>
                  )}
                </div>
              );
            })}
          </div>
        </section>
      </div>
    </>
  );
}
