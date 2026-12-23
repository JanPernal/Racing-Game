// Renders the sound engine offline. Checks level, clipping, NaN, engine pitch and cost; with a folder as argument it also writes WAV files to listen to.
#include "../src/synth.h"
#include <chrono>
#include <cmath>
#include <cstdio>
#include <functional>
#include <string>
#include <vector>
static int fails = 0; static std::string folder; const int SR = 48000;
static void check(bool ok, const std::string& what) { printf("%s %s\n", ok ? "ok  " : "FAIL", what.c_str()); fails += !ok; }
struct Take { std::vector<float> l, r; float rms = 0, peak = 0; bool bad = false; double cost = 0; };
static Take play(const char* name, float seconds, AudioParams& p, std::function<void(float)> drive) {
  Synth s(&p, float(SR)); Take t; int n = int(seconds * SR); t.l.resize(size_t(n)); t.r.resize(size_t(n)); auto a = std::chrono::steady_clock::now(); for (int i = 0; i < n; i += 256) { drive(float(i) / SR); s.render(&t.l[size_t(i)], &t.r[size_t(i)], std::min(256, n - i)); } t.cost = std::chrono::duration<double>(std::chrono::steady_clock::now() - a).count() / seconds;
  double e = 0; for (int i = 0; i < n; i++) for (float x : {t.l[size_t(i)], t.r[size_t(i)]}) { if (!std::isfinite(x)) t.bad = true; e += double(x) * x; t.peak = std::max(t.peak, std::fabs(x)); } t.rms = float(std::sqrt(e / (2 * n)));
  if (!folder.empty()) { FILE* f = fopen((folder + "/" + name + ".wav").c_str(), "wb"); if (f) { auto u32 = [&](uint32_t v) { fwrite(&v, 4, 1, f); }; auto u16 = [&](uint16_t v) { fwrite(&v, 2, 1, f); }; fwrite("RIFF", 1, 4, f); u32(uint32_t(36 + n * 4)); fwrite("WAVEfmt ", 1, 8, f); u32(16); u16(1); u16(2); u32(SR); u32(SR * 4); u16(4); u16(16); fwrite("data", 1, 4, f); u32(uint32_t(n * 4)); for (int i = 0; i < n; i++) for (float x : {t.l[size_t(i)], t.r[size_t(i)]}) u16(uint16_t(int16_t(std::fmax(-1.f, std::fmin(1.f, x)) * 32767))); fclose(f); } }
  printf("     %-12s rms %.3f peak %.3f, %.1f%% of one core\n", name, t.rms, t.peak, t.cost * 100); check(!t.bad && t.peak < 1 && t.rms > .004f, std::string(name) + ": finite, audible, not clipped"); return t; }
static float tone(const std::vector<float>& x, float hz) { double a = 0, b = 0; size_t from = x.size() / 2; for (size_t i = from; i < x.size(); i++) { double w = 6.283185307 * hz * double(i) / SR; a += x[i] * cos(w); b += x[i] * sin(w); } return float(std::sqrt(a * a + b * b) / double(x.size() - from)); }
// How far the strongest narrow line stands above the sound around it. Friction and crashes of damped panels are smooth (below about 3); ringing pipes are not.
static float ringing(const std::vector<float>& x, float from, float to) {
  const int W = 4800; std::vector<double> pw; for (float hz = 100; hz < 5000; hz += 10) { double e = 0; for (int at = int(from * SR); at + W < int(to * SR); at += W / 2) { double a = 0, b = 0, c = 2 * cos(6.283185307 * hz / SR); for (int i = 0; i < W; i++) { double w = .5 - .5 * cos(6.283185307 * i / W), q = x[size_t(at + i)] * w + c * a - b; b = a; a = q; } e += a * a + b * b - c * a * b; } pw.push_back(e); }
  double worst = 0; int n = int(pw.size()); for (int i = 0; i < n; i++) { double m = 0; int k = 0; for (int j = std::max(0, i - 4 - i / 5); j <= std::min(n - 1, i + 4 + i / 5); j++) { m += pw[size_t(j)]; k++; } worst = std::max(worst, pw[size_t(i)] / (m / k)); } return float(worst); }
static void quiet(AudioParams& p) { p.rain = 0; p.wet = 0; p.speed = 0; p.volAmbience = 0; p.volFx = 0; }
int main(int c, char** v) {
  if (c > 1) folder = v[1];
  const char* N[ENG_KINDS] = {"turbo6", "flat4", "v8", "high4", "v10", "kei3", "diesel"}; const float CYL[ENG_KINDS] = {6, 4, 8, 4, 10, 3, 4}; float lo = 1e9f, hi = 0;
  for (int k = 0; k < ENG_KINDS; k++) { AudioParams p; quiet(p); p.kind = k; float rpm = k == ENG_DIESEL ? 2400 : 4800; Take t = play((std::string("steady_") + N[k]).c_str(), 3, p, [&](float) { p.rpm = rpm; p.load = 1; }); float f = rpm / 120 * CYL[k], on = tone(t.l, f), off = std::max(tone(t.l, f * 1.037f), tone(t.l, f * .963f)); check(on > 8 * off, std::string(N[k]) + ": the firing frequency is " + std::to_string(int(f)) + " Hz"); lo = std::min(lo, t.rms); hi = std::max(hi, t.rms); }
  check(hi < 2.2f * lo, "engines are about equally loud");
  for (int k = 0; k < ENG_KINDS; k++) { AudioParams p; quiet(p); p.kind = k; float red = k == ENG_DIESEL ? 3600 : 7600; play((std::string("rev_") + N[k]).c_str(), 9, p, [&](float t) { float u = t < 1 ? 0 : t < 5 ? (t - 1) / 4 : t < 5.6f ? 1 : std::max(0.f, 1 - (t - 5.6f) / 2.4f); p.rpm = 900 + (red - 900) * u; p.load = t > 1 && t < 5.6f ? 1 : 0; }); }
  { AudioParams p; play("drive", 24, p, [&](float t) { float v = std::min(68.f, t * 6); static const float G[7] = {0, 3.35f, 2.24f, 1.63f, 1.27f, 1.02f, .84f}; int g = 1; while (g < 6 && v / .335f * G[g] * 3.75f * 9.549f > 7300) g++; static int was = 1; if (g != was) { was = g; p.shifts++; } p.rpm = std::max(1200.f, v / .335f * G[g] * 3.75f * 9.549f); p.load = t < 14 ? 1 : 0; p.speed = t < 14 ? v : std::max(0.f, v - (t - 14) * 8); p.slip = t > 15 && t < 17 ? .8f : 0; p.tunnel = t > 9 && t < 12; p.city = 1; if (t > 18 && p.impacts == 0) { p.impactGain = 1; p.impacts++; } p.scrape = t > 18.2f && t < 19.5f ? .8f : 0; if (t > 20 && p.thunder == 0) { p.thunderDist = .4f; p.thunder++; } }); }
  { AudioParams p; p.volEngine = 0; play("cabin_rain", 6, p, [&](float) { p.cabin = 1; }); play("forest", 6, p, [&](float) { p.cabin = 0; p.rain = 0; p.forest = 1; }); }
  { AudioParams p; quiet(p); p.volFx = 1; p.volEngine = 0; p.rpm = 0; Take h = play("hits", 12, p, [&](float t) { if (p.impacts < int(t / .25f)) { p.impactGain = 1; p.impacts++; } }); float z = ringing(h.l, .5f, 11.9f); check(z < 3, "crashes do not ring: strongest line " + std::to_string(z)); p.impacts = 0; play("crashes", 6, p, [&](float t) { int n = t < .2f ? 0 : 1 + int((t - .2f) / 1.4f); if (p.impacts < n) { p.impactGain = .25f * n; p.impacts++; } }); Take a = play("scrape", 8, p, [&](float t) { p.speed = t < 4 ? 12 : 45; p.scrape = .8f; }); float q = ringing(a.l, .5f, 7.9f); check(q < 3, "scraping does not ring: strongest line " + std::to_string(q)); play("squeal", 3, p, [&](float) { p.slip = .9f; p.speed = 22; p.wet = 0; }); }
  { AudioParams p; p.city = 1; p.forest = 1; p.tunnel = .5f; p.cabin = .5f; for (int i = 0; i < 3; i++) { p.rivals[i].vol = .6f; p.rivals[i].rpm = 5000 + 300 * i; p.rivals[i].kind = ENG_V10; } Take t = play("worst_case", 5, p, [&](float) { p.kind = ENG_V10; p.rpm = 7000; p.load = 1; p.speed = 60; p.slip = .8f; p.scrape = .5f; }); check(t.cost < .25, "everything at once stays under a quarter of one core"); }
  { AudioParams p; quiet(p); p.volEngine = 0; p.volMusic = 1; float calm = 0; for (float mood : {.24f, .62f, 1.f}) { Take t = play(("music_" + std::to_string(int(mood * 100))).c_str(), 40, p, [&](float) { p.mood = mood; }); check(t.rms > calm, "the music grows with the mood"); check(t.cost < .05, "music is cheap"); calm = t.rms; } }
  printf("%d failures\n", fails); return fails != 0;
}
