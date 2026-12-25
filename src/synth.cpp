#include "synth.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <vector>
namespace {
constexpr float TAU = 6.2831853f;
float clamp01(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
struct Noise { uint32_t s = 0x9E3779B9u; float operator()() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return float(int32_t(s)) * 4.6566e-10f; } float unit() { return (*this)() * .5f + .5f; } };
// State variable filter that stays stable while its cutoff moves. set() is called once per block.
struct Filter {
  float g = .1f, k = 1, a = 1, s1 = 0, s2 = 0, low = 0, band = 0, high = 0;
  void set(float hz, float q, float sr) { g = tanf(3.14159265f * std::clamp(hz, 10.f, sr * .45f) / sr); k = 1 / q; a = 1 / (1 + g * (g + k)); }
  void run(float x) { high = (x - (g + k) * s1 - s2) * a; float v = g * high; band = v + s1; s1 = band + v; v = g * band; low = v + s2; s2 = low + v; }
  float lp(float x) { run(x); return low; } float bp(float x) { run(x); return band * k; } float hp(float x) { run(x); return high; }
};
struct Delay {
  std::vector<float> b; int i = 0; void size(int n) { b.assign(size_t(std::max(n, 2)), 0.f); i = 0; }
  float read(int back) const { int n = int(b.size()), k = i - back; return b[size_t(k < 0 ? k + n : k)]; }
  void write(float x) { b[size_t(i)] = x; if (++i == int(b.size())) i = 0; }
};

// ------------------------------------------------------------ engine
// Every cylinder sends a pressure pulse down its own header pipe. The pipes meet in one or two collectors, each a resonating tube
// with an open end, followed by the silencer. Unequal headers and uneven firing give boxers and cross-plane V8s their burble.
struct EngineSpec { int cyl; float fire[10]; int bank[10]; float header[10]; float pipe; float redline; float bright, rough, turbo, whine, gain; float body[3]; };
const EngineSpec SPECS[ENG_KINDS] = {
  {6, {0, 120, 240, 360, 480, 600}, {0, 0, 0, 0, 0, 0}, {.62f, .66f, .60f, .64f, .61f, .67f}, 1.55f, 7800, .62f, .05f, 1, .2f, 1.00f, {118, 310, 980}},
  {4, {0, 180, 360, 540}, {0, 0, 0, 0}, {.42f, 1.12f, .46f, 1.18f}, 1.70f, 7400, .48f, .09f, .9f, .1f, 0.70f, {92, 240, 760}},
  {8, {0, 90, 180, 270, 360, 450, 540, 630}, {0, 1, 1, 0, 1, 0, 0, 1}, {.70f, .74f, .68f, .92f, .72f, .66f, .90f, .76f}, 1.95f, 7000, .52f, .08f, 0, .05f, 1.45f, {78, 190, 640}},
  {4, {0, 180, 360, 540}, {0, 0, 0, 0}, {.50f, .51f, .50f, .52f}, 1.15f, 9200, .85f, .05f, 0, .35f, 1.18f, {165, 520, 1650}},
  {10, {0, 72, 144, 216, 288, 360, 432, 504, 576, 648}, {0, 1, 0, 1, 0, 1, 0, 1, 0, 1}, {.50f, .52f, .51f, .53f, .50f, .52f, .51f, .50f, .53f, .52f}, 1.05f, 8800, .95f, .04f, 0, .4f, 1.80f, {190, 610, 2100}},
  {3, {0, 240, 480}, {0, 0, 0}, {.36f, .40f, .38f}, .95f, 7600, .40f, .10f, .4f, .15f, 0.72f, {145, 380, 1100}},
  {4, {0, 180, 360, 540}, {0, 0, 0, 0}, {.80f, .84f, .78f, .86f}, 2.3f, 3800, .30f, .14f, .6f, .1f, 1.00f, {66, 170, 900}},
  {2, {0, 360}, {0, 0}, {.4f, .4f}, 1, 9000, .3f, 0, 0, 0, .80f, {120, 300, 900}}};
struct Engine {
  const EngineSpec* e = &SPECS[0]; int kind = -1; float sr = 48000, ph = 0, rpm = 900, load = 0, spool = 0, pop = 0, whPh = 0, tbPh = 0, sway = 0; float amp[10], last[10]; Delay head[10], tube[2], intake; int hl[10], tl = 1, il = 1; float refl[2] = {}, inRefl = 0;
  Filter muf[2], muf2[2], body[3], air, airN, dc, hiss, tick; Noise n;
  float out = 0, turbo = 0;
  void setup(float rate) { sr = rate; for (auto& h : head) h.size(int(sr * .006f)); for (auto& t : tube) t.size(int(sr * .024f)); intake.size(int(sr * .008f)); pick(0); }
  void pick(int k) { k = std::clamp(k, 0, ENG_KINDS - 1); if (k == kind) return; kind = k; e = &SPECS[k]; // hot exhaust gas: sound travels at about 520 m/s
    for (int i = 0; i < 10; i++) { amp[i] = 1; last[i] = 0; hl[i] = std::clamp(int(e->header[i] / 520 * sr), 1, int(head[i].b.size()) - 1); } tl = std::clamp(int(2 * e->pipe / 520 * sr), 4, int(tube[0].b.size()) - 1); il = std::clamp(int(.62f / 345 * sr), 4, int(intake.b.size()) - 1); }
  void block() { float r = clamp01(rpm / e->redline), open = 700 + (2400 + 6000 * e->bright) * (.24f + .76f * load) * (.40f + .60f * r); for (auto& f : muf) f.set(open, .75f, sr); for (auto& f : muf2) f.set(open * 1.9f, .6f, sr); for (int i = 0; i < 3; i++) body[i].set(e->body[i] * (1 + .10f * r), i ? 1.6f : 1.1f, sr); air.set(240 + 420 * r, 1.3f, sr); airN.set(900 + 2600 * r, .7f, sr); dc.set(30, .7f, sr); hiss.set(3000 + 3500 * r, .6f, sr); tick.set(3400, 1.4f, sr); }
  float motor(float r) { // no pulses, only the hum of the coils and the soft whir of the teeth, both kept low and blurred by a little noise so that nothing whistles
    turbo = 0; const float w = n(), a = ph * TAU / 720; sway += (w - sway) * .0004f; const float slow = sway * 9, hum = sinf(a * 2) * .50f + sinf(a * 4 + slow) * .22f + sinf(a * 6 - slow) * .12f, whir = (sinf(a * 14 + slow * 3) * .16f + sinf(a * 22 - slow * 4) * .07f) * r * (1 - .5f * r), hush = airN.bp(w) * .10f * r;
    return out = ((hum * (.35f + .65f * load) * (1 - .45f * r) + whir * (.4f + .6f * load)) * smooth(r * 9) + hush) * e->gain * .52f; }
  static float smooth(float x) { x = clamp01(x); return x * x * (3 - 2 * x); }
  float run(float tr, float tlLoad) {
    rpm += (tr - rpm) * (tr > rpm ? .0016f : .0011f); load += (tlLoad - load) * (tlLoad > load ? .0014f : .0009f); ph += rpm * 6 / sr; if (ph >= 720) ph -= 720; const float r = clamp01(rpm / e->redline); if (kind == ENG_ELECTRIC) return motor(r); const float breath = .26f + .74f * load; float w = 7.5f + rpm * .0020f, col[2] = {0, 0}, suck = 0, noise = n();
    if (load < .08f && r > .45f && pop < .02f && n.unit() > 1 - 5.5f / sr * (.3f + e->bright)) pop = 1; // unburnt fuel igniting in the pipe on a closed throttle
    for (int i = 0; i < e->cyl; i++) { float d = ph - e->fire[i]; if (d < 0) d += 720; if (d < last[i]) { float j = e->rough * (1.6f - r) * (1.2f - .5f * load); amp[i] = 1 + n() * j; } last[i] = d;
      float x = d / w, p = x < 9 ? x * expf(1 - x) : 0; float push = d > 40 && d < 215 ? sinf((d - 40) * 3.14159f / 175) : 0; float s = (p * breath + push * push * .10f * (.5f + breath)) * amp[i]; s += noise * p * breath * (.05f + .07f * r); head[i].write(s); col[e->bank[i]] += head[i].read(hl[i]); if (d > 370 && d < 560) { float q = sinf((d - 370) * 3.14159f / 190); suck -= q * q * amp[i]; } }
    float bang = 0; if (pop > .001f) { bang = pop * (n() * .9f + 1.2f * pop) * 1.5f; pop *= .9965f; }
    float ex = 0; int banks = e->bank[1] || e->bank[2] ? 2 : 1; for (int b = 0; b < banks; b++) { float back = tube[b].read(tl); refl[b] += (back - refl[b]) * .34f; float y = col[b] + bang - refl[b] * .62f; tube[b].write(y); ex += muf[b].lp(y) * .8f + muf2[b].lp(y) * .2f; } ex /= sqrtf(float(e->cyl) * .5f); ex = dc.hp(ex);
    float o = ex * .62f + body[0].bp(ex) * .75f + body[1].bp(ex) * .55f + body[2].bp(ex) * (.30f + .55f * load * e->bright); o = tanhf(o * (.9f + .9f * load)) * (.42f + .38f * load + .20f * r);
    float back = intake.read(il); inRefl += (back - inRefl) * .5f; float iy = suck * (.25f + .75f * load) - inRefl * .45f; intake.write(iy); float in = air.bp(iy) * .34f + airN.bp(noise * fabsf(suck)) * .09f * load; // induction roar
    whPh += rpm / 60 * 11.7f / sr; whPh -= floorf(whPh); float whine = sinf(TAU * whPh) * e->whine * r * r * .008f; float valve = tick.bp(noise) * powf(.5f + .5f * sinf(ph * TAU / 720 * e->cyl), 8) * (kind == ENG_DIESEL ? .30f : .035f) * (1 - .6f * r);
    spool += (load * clamp01(rpm / e->redline * 1.25f) - spool) * .00005f * 48000 / sr; tbPh += (2600 + 8200 * spool) / sr; tbPh -= floorf(tbPh); turbo = e->turbo * (sinf(TAU * tbPh) * .003f + hiss.bp(noise) * .030f) * spool * spool;
    out = (o * .92f + in + whine + valve) * e->gain; return out; }
};

// ------------------------------------------------------------ bodywork
// A car body is painted sheet over foam and plastic: it is heavily damped, so nothing in here may ring. A crash is a dull thump, then a
// crowd of short crunches (panels folding), then crumbs. Scraping is broad friction noise whose pressure keeps changing.
struct Body {
  struct Grain { Filter f; float e = 0, fall = 1, gain = 0; }; static constexpr int N = 12; Grain g[N]; int k = 0; Noise n, m;
  Filter low, thump, rubLow, rubMid, rubHigh, press, chat; float t = 9, hard = 0, ph = 0, knock = 0, sr = 48000;
  void setup(float rate, uint32_t seed) { sr = rate; n.s = seed; m.s = seed * 31 + 7; low.set(170, .6f, sr); thump.set(480, .55f, sr); press.set(7, .6f, sr); chat.set(46, .6f, sr); for (auto& q : g) q.f.set(600, .7f, sr); block(0); }
  void block(float v) { rubLow.set(210 + 90 * v, .5f, sr); rubMid.set(760 + 700 * v, .45f, sr); rubHigh.set(2300 + 2100 * v, .45f, sr); }
  void grain(float hz, float ms, float gain) { Grain& q = g[k = (k + 1) % N]; q.f.set(hz, .75f, sr); q.e = 1; q.fall = expf(-1 / (ms * .001f * sr)); q.gain = gain; }
  void hit(float v) { if (t < .5f && v < hard * .8f) { hard = std::max(hard, v); knock = std::max(knock, v * .5f); return; } hard = v; t = 0; ph = 0; knock = v; }
  float run(float rub, float v) {
    float x = n(), y = m(), o = 0;
    if (t < 1.6f) { t += 1 / sr; float a = std::min(1.f, t * 900), dense = hard * (420 * expf(-t * 13) + 34 * expf(-t * 3.2f)); if (n.unit() < dense / sr) { float late = clamp01(t * 2.2f), u = n.unit(); grain((240 + 1500 * u * u) * (1 + 1.3f * late), (3 + 15 * n.unit()) * (1 - .6f * late), (.35f + .65f * n.unit()) * hard * (expf(-t * 4.5f) + .10f)); }
      ph += (34 + 46 * expf(-t * 34)) / sr; o += a * hard * (sinf(TAU * ph) * expf(-t * 15) * 1.15f + low.lp(x) * expf(-t * 11) * 3.6f + thump.bp(y) * expf(-t * 24) * 2.6f); }
    if (knock > .002f) { o += thump.bp(y) * knock * .9f; knock *= 1 - 30 / sr; }
    for (auto& q : g) if (q.e > .003f) { o += q.f.bp(x) * q.e * q.gain * 1.9f; q.e *= q.fall; }
    if (rub > .003f) { float pr = std::clamp(.55f + 26 * press.lp(y), .12f, 1.5f), c = std::clamp(.75f + 9 * chat.bp(x), .25f, 1.6f); if (n.unit() < 26 * rub * (.4f + v) / sr) grain(260 + 900 * n.unit(), 5 + 9 * n.unit(), .5f * rub); o += (rubLow.bp(x) * 1.25f + rubMid.bp(y) * .85f * c + rubHigh.bp(x) * (.16f + .30f * v) * c) * rub * pr * (.45f + .55f * v); }
    return o; }
};

// Things breaking at the roadside. As with the car body nothing rings: a blow, then a shower of short dull knocks whose pitch, length and
// density belong to the material. Wood cracks first and rustles afterwards, stone thuds and crumbles, sheet steel tears.
struct Wreck {
  struct Kind { float thump, blow, lo, hi, ms, rate, fall, hiss, hissHz, hissFall; }; Kind k{}; Filter low, wide, air; struct Bit { Filter f; float e = 0, fall = 1, gain = 0; } b[14]; int at = 0; Noise n, m; float t = 9, g = 0, ph = 0, sr = 48000;
  void setup(float rate) { sr = rate; n.s = 9001; m.s = 1234567; low.set(150, .6f, sr); wide.set(900, .5f, sr); air.set(2500, .5f, sr); for (auto& q : b) q.f.set(500, .7f, sr); }
  void start(int kind, float gain) { static const Kind K[5] = {{}, {1.0f, 1.5f, 420, 2100, 9, 190, 5.0f, .55f, 2300, 7}, {1.5f, 1.8f, 150, 900, 14, 230, 3.4f, .60f, 1300, 3.0f}, {1.1f, 2.6f, 380, 2600, 5, 150, 4.2f, .50f, 3600, 1.5f}, {1.4f, 1.6f, 220, 1500, 11, 160, 4.4f, .45f, 2600, 5}}; if (t < .16f && gain < g * 1.1f) { g = std::min(1.3f, g + gain * .12f); t = std::min(t, .10f); return; } k = K[std::clamp(kind, 0, 4)]; g = gain; t = 0; ph = 0; air.set(k.hissHz, .5f, sr); wide.set(k.hi * .6f, .5f, sr); }
  float run() { if (t > 3) return 0; t += 1 / sr; float x = n(), y = m(), a = std::min(1.f, t * 1200), o = 0; ph += (38 + 50 * expf(-t * 30)) / sr; o += a * (sinf(TAU * ph) * expf(-t * 14) * k.thump + low.lp(x) * expf(-t * 12) * 2.6f * k.thump + wide.bp(y) * expf(-t * 46) * k.blow);
    if (n.unit() < k.rate * expf(-t * k.fall) / sr) { Bit& q = b[at = (at + 1) % 14]; float u = n.unit(); q.f.set(k.lo + (k.hi - k.lo) * u * u, .8f, sr); q.e = 1; q.fall = expf(-1 / (k.ms * (.5f + n.unit()) * .001f * sr)); q.gain = (.3f + .7f * n.unit()) * (.25f + .75f * expf(-t * k.fall * .8f)); }
    for (auto& q : b) if (q.e > .003f) { o += q.f.bp(x) * q.e * q.gain * 1.8f; q.e *= q.fall; } o += air.bp(y) * k.hiss * a * expf(-t * k.hissFall); return o * g; }
};

struct Pop { // a crack from the exhaust: a short burst of noise with a dull push behind it
  Filter body, snap; Noise n; float e = 0, g = 0, ph = 0, sr = 48000; void setup(float r) { sr = r; n.s = 4711; body.set(260, .7f, sr); snap.set(1300, .6f, sr); } void start(float gain) { g = gain; e = 1; ph = 0; }
  float run() { if (e < .001f) return 0; float x = n(); ph += 92 / sr; e *= expf(-1 / (.022f * sr)); return (body.bp(x) * 2.4f * sqrtf(e) + snap.bp(x) * 1.3f * e + sinf(TAU * ph) * .8f * sqrtf(e)) * g; } };
// Night-drive music made on the fly: warm chords, then bass, drums, a plucked figure and a quiet melody as the mood rises.
struct Music {
  struct Osc { float ph = 0; float saw(float inc) { ph += inc; ph -= floorf(ph); float s = 2 * ph - 1; float t = ph; if (t < inc) { t /= inc; s -= t + t - t * t - 1; } else if (t > 1 - inc) { t = (t - 1) / inc; s -= t * t + t + t + 1; } return s; } float sine(float inc) { ph += inc; ph -= floorf(ph); return sinf(TAU * ph); } };
  float sr = 48000, clock = 0, mood = .3f, chord[5] = {}, target[5] = {}, padE = 0; int step = -1; Osc pad[10], bass, sub, arp, arp2, lead, kick; Filter padL, padR, bassF, arpF, leadF, snF, hatF, clapF; Noise n; float bassHz = 55, bassE = 0, arpHz = 440, arpE = 0, leadHz = 440, leadTo = 440, leadE = 0, leadGate = 0, kickE = 0, kickT = 9, snE = 0, hatE = 0, hatFall = .999f, vib = 0; Delay dl, dr; int dn = 1; float fallA = 0, fallB = 0;
  void setup(float r) { sr = r; n.s = 20231; dn = int(sr * 60 / BPM * .75f); dl.size(dn + 4); dr.size(dn + 4); snF.set(1900, .6f, sr); hatF.set(8200, .7f, sr); clapF.set(1150, .8f, sr); leadF.set(1700, .6f, sr); }
  static constexpr float BPM = 100; static float hz(float midi) { return 440 * powf(2, (midi - 69) / 12); }
  void block() { padL.set(420 + 900 * mood, .55f, sr); padR.set(450 + 950 * mood, .55f, sr); bassF.set(180 + 700 * bassE * (.4f + mood), .9f, sr); arpF.set(700 + 2600 * arpE * mood, .8f, sr); fallA = expf(-1 / (.20f * sr)); fallB = expf(-1 / (.32f * sr)); }
  void beat() { // sixteenth notes; eight bars of IVmaj7 V iii7 vi7, the second time round with a turn at the end
    static const int CH[8][5] = {{53, 57, 60, 64, 41}, {55, 59, 62, 65, 43}, {52, 55, 59, 62, 40}, {57, 60, 64, 67, 45}, {53, 57, 60, 64, 41}, {55, 59, 62, 65, 43}, {57, 60, 64, 67, 45}, {55, 60, 62, 64, 48}}; static const int MEL[32] = {76, 0, 0, 74, 72, 0, 0, 0, 74, 0, 0, 71, 67, 0, 0, 0, 71, 0, 0, 74, 76, 0, 0, 0, 72, 0, 0, 0, 0, 0, 69, 71};
    step = (step + 1) % 256; int bar = step / 16 % 8, s = step % 16, round = step / 128; const int* c = CH[bar]; if (!s) { for (int i = 0; i < 4; i++) target[i] = hz(float(c[i])); if (chord[0] == 0) for (int i = 0; i < 4; i++) chord[i] = target[i]; }
    if (mood > .30f) { static const int P[16] = {1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 2, 0}; if (P[s]) { bassHz = hz(float(c[4] + (P[s] == 2 ? 12 : 0))); bassE = 1; } } if (mood > .45f) { if (s == 0 || s == 8 || (s == 10 && bar % 2) || (mood > .8f && s % 4 == 0)) { kickE = 1; kickT = 0; } if (s == 4 || s == 12) snE = 1; if (s % 2 == 0 || (mood > .75f)) { hatE = s % 4 == 2 ? .9f : .45f; hatFall = expf(-1 / ((s % 4 == 2 ? .055f : .020f) * sr)); } if (bar == 7 && s > 11 && mood > .7f) snE = .5f + .12f * (s - 12); }
    if (mood > .60f) { static const int A[16] = {0, 2, 1, 3, 2, 1, 3, 2, 0, 2, 1, 3, 2, 3, 1, 2}; arpHz = hz(float(c[A[s]] + 12 + (s % 8 == 7 ? 12 : 0))); arpE = s % 4 ? .7f : 1; } if (mood > .82f && round) { if (s % 4 == 0) { int m = MEL[bar * 4 + s / 4]; if (m) { leadTo = hz(float(m)); leadGate = 1; if (leadE < .05f) leadHz = leadTo; } else if (s == 12) leadGate = 0; } } else leadGate = 0; }
  void run(float want, float& L, float& R) {
    mood += (want - mood) * .6f / sr; clock += BPM / 60 * 4 / sr; if (clock >= 1) { clock -= 1; beat(); } float duck = 1 - .45f * kickE, l = 0, r = 0, a = 0; for (int i = 0; i < 4; i++) { chord[i] += (target[i] - chord[i]) * (12 / sr); float f = chord[i] / sr; l += pad[i * 2].saw(f * 1.0031f); r += pad[i * 2 + 1].saw(f * .9968f); } l = padL.lp(l) * .075f * duck; r = padR.lp(r) * .075f * duck;
    bassE *= fallB; float b = bassF.lp(bass.saw(bassHz / sr) * .8f) + sub.sine(bassHz / sr) * .8f; a += b * std::min(1.f, bassE * 1.6f) * .20f * duck; kickT += 1 / sr; kickE *= expf(-1 / (.16f * sr)); a += kick.sine((46 + 105 * expf(-kickT * 38)) / sr) * kickE * .42f; float w = n(); snE *= 1 - 7.5f / sr * 1.4f; a += (snF.bp(w) * .15f + clapF.bp(w) * .13f) * snE * snE; hatE *= hatFall; float h = hatF.hp(n()) * hatE * .035f; l += h * .8f; r += h * 1.1f;
    arpE *= fallA; float p = arpF.lp(arp.saw(arpHz / sr) + arp2.saw(arpHz * 1.004f / sr)) * arpE * .055f; leadE += (leadGate - leadE) * (leadGate > leadE ? 14 : 4) / sr; leadHz += (leadTo - leadHz) * 22 / sr; vib += 5.2f / sr; vib -= floorf(vib); float q = leadF.lp(lead.saw(leadHz * (1 + .0035f * sinf(TAU * vib)) / sr)) * leadE * .060f;
    float el = dl.read(dn), er = dr.read(dn); dl.write((p * .6f + q * .7f) + er * .42f); dr.write((p * .3f + q * .4f) + el * .42f); L = l + a + p * .9f + q + el * .5f; R = r + a + p * .7f + q + er * .5f; }
};
// ------------------------------------------------------------ room
struct Room { // eight-line feedback network: street canyon, tunnel or open woodland
  Delay d[8]; int len[8]; float lp[8] = {}, decay = .4f, damp = .4f; void setup(float sr) { static const float ms[8] = {31.7f, 37.1f, 43.3f, 49.9f, 58.7f, 67.3f, 76.1f, 88.9f}; for (int i = 0; i < 8; i++) { len[i] = int(ms[i] * .001f * sr); d[i].size(len[i] + 2); } }
  void run(float x, float& l, float& r) { float v[8]; for (int i = 0; i < 8; i++) { float s = d[i].read(len[i]); lp[i] += (s - lp[i]) * (1 - damp); v[i] = lp[i]; } l = v[0] - v[2] + v[4] - v[6]; r = v[1] - v[3] + v[5] - v[7]; for (int s = 1; s < 8; s *= 2) for (int i = 0; i < 8; i++) if (!(i & s)) { float a = v[i], b = v[i | s]; v[i] = a + b; v[i | s] = a - b; } for (int i = 0; i < 8; i++) d[i].write(x * (i & 1 ? .5f : -.5f) + v[i] * .35355f * decay); } };
struct Drops { // single drops on a surface: short dull ticks of noise, never a note
  static constexpr int N = 14; Filter f[N]; float e[N] = {}, p[N] = {}; int k = 0; Noise n;
  void run(float sr, float rate, float lo, float hi, float fall, float& l, float& r) { if (n.unit() < rate / sr) { k = (k + 1) % N; f[k].set(lo * powf(hi / lo, n.unit()), .8f, sr); float u = n.unit(); e[k] = .15f + .85f * u * u; p[k] = n.unit(); } float x = n() * 2.2f; for (int i = 0; i < N; i++) if (e[i] > .001f) { float s = f[i].bp(x) * e[i]; e[i] *= 1 - fall / sr; l += s * (1 - p[i]); r += s * p[i]; } } };
}  // namespace

struct Synth::Impl {
  AudioParams* p; float sr; Engine me, riv[3]; Body car; Wreck wreck; Pop pop; Music music; float vM = 0; Room room; Drops roof, leaves; Noise n, n2; Filter windL, windR, windHi, roadLo, roadHi, spray, sprayR, sq1, sq2, sq3, skid, rainL, rainR, rainLo, roofLo, thud, bov, cityLo, cricket, cab, cabR, leafF, outLp;
  float ms = 0, slip = 0, spd = 0, scr = 0, rain = 0, wet = 0, tun = 0, city = 0, forest = 0, cabin = 0, rv[3] = {}, rp[3] = {}, gust = 0, gustT = 0, blow = 0, blowPh = 0, lastLoad = 0, shift = 0, shiftPh = 0, beepT = 0, beepPh = 0, beepHz = 0, tick = 0, tickPh = 0, sqPh = 0, sqPh2 = 0, sqJ = 0, squeal = 0, cr = 0, crPh = 0, boom[3] = {}, boomAt[3] = {}, boomFc = 0, boomT = 99, limit = 1; int nSmash = 0, nPop = 0, nImp = 0, nShift = 0, nBeep = 0, nTick = 0, nThunder = 0, nClick = 0; float blowWait = 0, horn = 0, hoPh[2] = {}, gas = 0, relay = 0; Filter hoA, hoB, gasF;
  Impl(AudioParams* q, float rate) : p(q), sr(rate) { me.setup(sr); uint32_t s = 77; for (auto& r : riv) { r.setup(sr); r.n.s = s *= 3; } car.setup(sr, 4242); wreck.setup(sr); nSmash = p->smashes; music.setup(sr); pop.setup(sr); nPop = p->pops; room.setup(sr); n2.s = 12345; roof.n.s = 999; leaves.n.s = 31337; nImp = p->impacts; nShift = p->shifts; nBeep = p->beeps; nTick = p->ticks; nThunder = p->thunder; nClick = p->clicks; hoA.set(1150, .8f, sr); hoB.set(2600, .6f, sr); gasF.set(3600, .5f, sr); }
  void render(float* L, float* R, int count) {
    if (int k = p->impacts; k != nImp) { nImp = k; car.hit(std::clamp(p->impactGain.load(), .08f, 1.3f)); } if (int k = p->shifts; k != nShift) { nShift = k; shift = 1; shiftPh = 0; } if (int k = p->beeps; k != nBeep) { nBeep = k; beepT = .24f; beepHz = p->beepHz; } if (int k = p->ticks; k != nTick) { nTick = k; tick = 1; tickPh = 0; }
    if (int k = p->clicks; k != nClick) { nClick = k; relay = 1; }
    if (int k = p->pops; k != nPop) { nPop = k; pop.start(p->popGain); }
    if (int k = p->smashes; k != nSmash) { nSmash = k; wreck.start(p->smashKind, std::clamp(p->smashGain.load(), .1f, 1.2f)); }
    if (int k = p->thunder; k != nThunder) { nThunder = k; boomT = 0; float far = clamp01(p->thunderDist); boomFc = 900 - 700 * far; for (int i = 0; i < 3; i++) { boom[i] = 0; boomAt[i] = i * (.35f + .9f * n.unit()); } }
    for (int at = 0; at < count; at += 32) block(L + at, R + at, std::min(32, count - at)); }
  void block(float* L, float* R, int count) {
    const float rpm = p->rpm, load = clamp01(p->load), tSpd = p->speed, rush = p->rush, tSlip = clamp01(p->slip), tScr = clamp01(p->scrape), tRain = p->rain, tWet = p->wet, tTun = p->tunnel, tCity = p->city, tFor = p->forest, tCab = p->cabin, m = p->master, vE = p->volEngine, vF = p->volFx, vA = p->volAmbience; me.pick(p->kind); me.block(); const float hornWant = p->horn, gasWant = p->gas, hornHz = p->kind == ENG_KEI3 ? 440.f : 345.f; const float tMus = p->volMusic, tMood = clamp01(p->mood); music.block(); car.block(clamp01(spd / 45)); float ro[3], rl[3], rr[3], rVol[3]; for (int i = 0; i < 3; i++) { riv[i].pick(p->rivals[i].kind); riv[i].block(); ro[i] = 0; rl[i] = p->rivals[i].load; rr[i] = p->rivals[i].rpm; rVol[i] = p->rivals[i].vol; }
    if (lastLoad > .55f && load < .15f && me.spool > .35f && me.e->turbo > 0) { blow = me.spool * me.e->turbo; blowPh = 0; me.spool *= .35f; } lastLoad += (load - lastLoad) * .2f;
    float v = clamp01(spd / 75); if ((gustT -= count / sr) < 0) { gustT = .25f + 1.1f * n.unit(); gust = n(); }
    windL.set(210 + 620 * v + 90 * gust, .7f, sr); windR.set(230 + 580 * v - 80 * gust, .7f, sr); windHi.set(1500 + 2400 * v, .6f, sr); roadLo.set(90 + 130 * v, .8f, sr); roadHi.set(620 + 700 * v, .7f, sr); spray.set(3600 + 1700 * v, .55f, sr); sprayR.set(4100 + 1500 * v, .55f, sr); skid.set(1300 + 900 * slip, .7f, sr); float f0 = 520 + 210 * slip + 80 * v; sq1.set(f0 * 1.06f, 3.2f, sr); sq2.set(f0 * 1.9f, 1.6f, sr); sq3.set(f0 * 3.1f, 1.2f, sr);
    rainL.set(4300, .5f, sr); rainR.set(4900, .5f, sr); rainLo.set(720, .5f, sr); roofLo.set(420, .7f, sr); thud.set(260, 1.2f, sr); bov.set(2300, .8f, sr); cityLo.set(130, .6f, sr); cricket.set(4200, 9, sr); leafF.set(2400, .5f, sr); outLp.set(boomFc / (1 + boomT * .9f) + 40, .6f, sr); float cut = 20000 - 18300 * cabin; cab.set(cut, .65f, sr); cabR.set(cut, .65f, sr);
    room.decay = std::clamp(.52f + .40f * tun + .16f * city, 0.f, .93f); room.damp = .55f - .33f * tun + .15f * forest; float send = .05f + .50f * tun + .13f * city + .07f * forest, k1 = 1 - expf(-count / sr * 9), kS = 1 - expf(-count / sr * 2.5f);
    tun += (tTun - tun) * kS; city += (tCity - city) * kS; forest += (tFor - forest) * kS; rain += (tRain - rain) * kS; wet += (tWet - wet) * kS; cabin += (tCab - cabin) * k1; spd += (tSpd - spd) * k1; float open = 1 - tun * .9f; float squealT = tSlip * clamp01(spd / 6) * (1 - .62f * wet);
    for (int i = 0; i < count; i++) {
      float w = n(), u = n2(); ms += (m - ms) * .001f; slip += (tSlip - slip) * .0022f; squeal += (squealT - squeal) * .0016f; scr += (tScr - scr) * (tScr > scr ? .002f : .00025f);
      float e = me.run(rpm, load) * .50f, l = 0, r = 0, dry = 0; float eng = (e + me.turbo) * vE;
      if (blow > .002f) { blowPh += (24 + 30 * blow) / sr; eng += bov.bp(w) * blow * (.65f + .35f * sinf(TAU * blowPh)) * .30f * vE; blow *= 1 - 5.2f / sr; }
      if (shift > .002f) { shiftPh += 130 / sr; dry += (sinf(TAU * shiftPh * .6f) * .14f + thud.bp(w) * .30f) * shift * vF; shift *= 1 - 38 / sr; }
      if (relay > .002f) { dry += (thud.bp(u) * .5f + w * .05f) * relay * .95f * vF; relay *= 1 - 90 / sr; }
      gas += (gasWant - gas) * .0009f; if (gas > .002f) dry += (gasF.bp(u) * .10f + thud.lp(w) * .05f) * gas * vF;
      horn += (hornWant - horn) * (hornWant > horn ? .006f : .003f); if (horn > .002f) { float x = 0; for (int q = 0; q < 2; q++) { hoPh[q] += hornHz * (q ? 1.24f : 1) / sr; hoPh[q] -= floorf(hoPh[q]); x += tanhf(3.2f * sinf(TAU * hoPh[q]) + 1.1f); } dry += (hoA.bp(x) * .75f + hoB.bp(x) * .30f + x * .06f) * horn * .30f * vF; } // two steel membranes a third apart, driven hard, through a short flare
      for (int q = 0; q < 3; q++) { rv[q] += (rVol[q] - rv[q]) * .0006f; if (rv[q] < .002f) continue; float o = riv[q].run(rr[q], rl[q]) * rv[q] * .42f * vE; rp[q] += (p->rivals[q].pan.load(std::memory_order_relaxed) - rp[q]) * .0006f; l += o * (1 - .8f * std::max(rp[q], 0.f)); r += o * (1 + .8f * std::min(rp[q], 0.f)); }
      float v2 = v * v; float wn = (v2 * .30f + rush * v * (.10f + .24f * v)) * vF; l += (windL.lp(w) * 1.5f + windHi.bp(u) * .16f * v) * wn; r += (windR.lp(u) * 1.5f + windHi.low * .05f * v) * wn;
      float road = (roadLo.bp(u) * 1.7f + roadHi.bp(w) * .55f * (1 - .4f * wet)) * v * (.20f + .07f * rush) * vF; dry += road; float sp = wet * v * (.5f + .5f * v) * .15f * vF; l += spray.bp(w) * sp; r += sprayR.bp(u) * sp;
      if (squeal > .002f || slip > .02f) { sqJ += (w * .5f - sqJ) * .010f; sqPh += f0 * (1 + sqJ * 1.9f) / sr; sqPh -= floorf(sqPh); sqPh2 += f0 * 1.27f * (1 - sqJ * 2.3f) / sr; sqPh2 -= floorf(sqPh2); float saw = (sqPh * 2 - 1) * .30f + (sqPh2 * 2 - 1) * .24f + w * 1.35f; dry += ((sq1.bp(saw) * .8f + sq2.bp(saw) * .42f + sq3.bp(saw) * .22f) * squeal * .24f + skid.bp(u) * slip * v * .30f) * vF; }
      dry += (car.run(scr, v) * .52f + wreck.run() * .50f + pop.run() * .42f) * vF;
      // surroundings: rain outside or on the roof, thunder, city hum, forest
      float al = 0, ar = 0, out = 1 - cabin;
      if (rain > .005f) { float air = rain * open; al += (rainL.hp(w) * .020f + rainLo.bp(u) * .040f) * air * (.35f + .65f * out); ar += (rainR.hp(u) * .020f + rainLo.low * .030f) * air * (.35f + .65f * out); float dl = 0, dr = 0; roof.run(sr, 90 * air + .01f, 700, 3400, 150, dl, dr); float body = roofLo.bp(w) * .07f * cabin * air; al += dl * .05f * (.4f + 1.1f * cabin) + body; ar += dr * .05f * (.4f + 1.1f * cabin) + body; }
      if (city > .01f) { float h = cityLo.lp(u) * .16f * city; al += h; ar += h; }
      if (forest > .01f) { crPh += 1 / sr; if (crPh > 1.7f) crPh -= 1.7f; float trill = crPh < .9f ? std::max(0.f, sinf(TAU * crPh * 21)) * sinf(3.14159f * crPh / .9f) : 0; float c = cricket.bp(w) * trill * .10f * forest * (1 - .75f * rain); float lv = leafF.bp(u) * (.022f + .016f * gust) * forest; float dl = 0, dr = 0; leaves.run(sr, 26 * rain * forest + .01f, 350, 1500, 210, dl, dr); al += c * .8f + lv + dl * .06f; ar += c * .35f + lv + dr * .06f; }
      if (boomT < 12) { boomT += 1 / sr; float b = 0; for (int q = 0; q < 3; q++) { float x = boomT - boomAt[q]; if (x > 0) b += std::min(1.f, x * 14) * expf(-x * (.55f + .35f * q)); } float t = outLp.lp(w) * b * (1.5f - .8f * clamp01(p->thunderDist.load(std::memory_order_relaxed))); al += t; ar += t * .92f; }
      // the engine is heard through the cabin or in the open; the room adds the reflections
      l += eng + dry; r += eng + dry; float wl = 0, wr = 0; room.run((l + r) * .5f * send, wl, wr); l += wl * .8f; r += wr * .8f; l += al * 3.2f * vA; r += ar * 3.2f * vA;
      if (cabin > .003f) { l = cab.lp(l) * (1 + .25f * cabin); r = cabR.lp(r) * (1 + .25f * cabin); }
      vM += (tMus - vM) * .0004f; if (vM > .0005f) { float a, b; music.run(tMood, a, b); l += a * vM; r += b * vM; } float ui = 0; if (beepT > 0) { beepT -= 1 / sr; beepPh += beepHz / sr; beepPh -= floorf(beepPh); ui += (sinf(TAU * beepPh) + .22f * sinf(TAU * 3 * beepPh)) * std::min(1.f, beepT * 12) * .17f; } if (tick > .002f) { tickPh += (1500 + 900 * tick) / sr; ui += sinf(TAU * tickPh) * tick * .10f; tick *= 1 - 95 / sr; }
      l = (l + ui * vF) * ms; r = (r + ui * vF) * ms; float pk = std::max(fabsf(l), fabsf(r)); limit = pk * limit > .82f ? .82f / pk : limit + (1 - limit) * .00006f; L[i] = tanhf(l * limit); R[i] = tanhf(r * limit); } }
};
Synth::Synth(AudioParams* p, float sampleRate) : d(new Impl(p, sampleRate)) {}
Synth::~Synth() = default;
void Synth::render(float* l, float* r, int n) { d->render(l, r, n); }
