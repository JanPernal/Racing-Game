// Constants and small helpers that pages in the browser and on the server both use.
export const REPO = "https://github.com/JanPernal/Racing-Game";
export const DOWNLOAD = { windows: `${REPO}/releases/latest/download/NeonShuto-Windows.zip`, mac: `${REPO}/releases/latest/download/NeonShuto-Mac.zip` };
/** In the order of CARS[] in ../src/physics.cpp: a result stores the index. */
export const CAR_NAMES = ["Kurogane GT", "Tenrai V10", "Mikazuki RS", "Raijin V8", "Hokuto X9", "Shiranui E", "Kobako", "Shirogane", "Hayate 1.7", "Tsubame C"];
export const USERNAME = /^[a-zA-Z0-9_]{3,16}$/;

/**
 * Where to go after signing in, but only within this site: one leading slash, not followed by another, no backslash,
 * and no spaces or control characters, which browsers strip before they read the address.
 */
export const safeNext = (value: unknown, fallback = "/account"): string => (typeof value === "string" && /^\/(?!\/)[!-[\]-~]*$/.test(value) ? value : fallback);
export const one = (value: string | string[] | undefined): string => (typeof value === "string" ? value : "");
