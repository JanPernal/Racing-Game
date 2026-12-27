import { getImageProps } from "next/image";
import type { ComponentProps, ReactNode } from "react";
import { levelOf } from "@/lib/game";

export const button = "inline-flex min-h-11 items-center justify-center px-5 py-2 font-display text-lg font-bold uppercase italic tracking-wide disabled:opacity-60";
export const primary = `${button} bg-accent text-bg hover:bg-white`;
export const secondary = `${button} border border-white/40 text-white hover:border-white`;
export const link = "text-white underline decoration-accent decoration-2 underline-offset-4 hover:text-accent";

export const Page = ({ title, children, narrow }: { title: string; children: ReactNode; narrow?: boolean }) => (
  <div className={`mx-auto w-full px-4 py-10 sm:px-6 ${narrow ? "max-w-md" : "max-w-5xl"}`}>
    <h1 className="heading mb-6 text-4xl break-words sm:text-5xl">{title}</h1>
    {children}
  </div>
);

export function Field({ label, hint, ...input }: ComponentProps<"input"> & { label: string; name: string; hint?: string }) {
  const id = `field-${input.name}`;
  return (
    <div>
      <label htmlFor={id} className="mb-1 block text-sm font-semibold">{label}</label>
      <input id={id} aria-describedby={hint ? `${id}-hint` : undefined} className="min-h-11 w-full border border-white/40 bg-panel px-3 text-white" {...input} />
      {hint && <p id={`${id}-hint`} className="mt-1 text-sm text-dim">{hint}</p>}
    </div>
  );
}

export const Alert = ({ children, good }: { children: ReactNode; good?: boolean }) =>
  children ? <p role={good ? "status" : "alert"} className={`border-l-4 bg-panel px-3 py-2 ${good ? "border-white" : "border-accent"}`}>{children}</p> : null;

export const Stat = ({ label, value }: { label: string; value: ReactNode }) => (
  <div className="border-t border-white/15 pt-2">
    <dt className="text-sm text-dim">{label}</dt>
    <dd className="heading text-2xl">{value}</dd>
  </div>
);

export function Level({ xp }: { xp: number }) {
  const { level, into, next } = levelOf(xp);
  return (
    <div>
      <p className="heading text-3xl text-amber">Level {level}</p>
      {/* <progress>, because the Content-Security-Policy allows no style attributes */}
      <progress className="level mt-1 block h-2 w-full" value={into} max={next} aria-label={`Experience towards level ${level + 1}`} />
      <p className="mt-1 text-sm text-dim">{Math.round(into).toLocaleString("en")} of {next.toLocaleString("en")} XP to level {level + 1}</p>
    </div>
  );
}

/** A game picture from public/. The style that next/image adds is dropped, the Content-Security-Policy would block it. */
export function Picture({ className, preload, ...image }: { src: string; alt: string; width: number; height: number; className?: string; preload?: boolean }) {
  const { props } = getImageProps({ ...image, ...(preload ? { loading: "eager" as const, fetchPriority: "high" as const } : {}) });
  return (
    <picture>
      <img {...props} style={undefined} alt={image.alt} className={className} />
    </picture>
  );
}
