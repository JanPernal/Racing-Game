import type { MetadataRoute } from "next";
import { connection } from "next/server";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  await connection();
  const site = process.env.BETTER_AUTH_URL ?? "http://localhost:3000";
  return ["/", "/rankings", "/signup", "/login", "/privacy"].map((path) => ({ url: new URL(path, site).href }));
}
