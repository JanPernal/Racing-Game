#include "physics.h"
#include "synth.h" // the engines have names there
constexpr float G = 9.81f;
float engineTorque(float r) { // Nm, broad turbo plateau that falls away near the limiter
  float x = r / 1000; float t = 230 + 330 * smooth01(1.2f, 3.6f, x) - 150 * smooth01(6.2f, 8.2f, x); return r > REDLINE ? 0 : t; }

void Car::place(f3 g, f3 dir) { soak = wade = 0;
  dir.y = 0; dir = norm(dir); float yaw = atan2f(-dir.x, -dir.z); q = simd_quaternion(yaw, V3(0, 1, 0)); p = g + V3(0, COM + 0.01f, 0); v = w = V3(0, 0, 0); gear = 1; rpm = IDLE; hint = -1; stuck = 0; steer = 0; shift = 0; clutch = 1; gas = slideT = slideA = slideV = tow = towWant = boost = 0;
  for (int i = 0; i < 4; i++) { wh[i] = Wheel(); wh[i].local = V3((i & 1) ? spec.track : -spec.track, R - COM, i < 2 ? -spec.wbF : spec.wbR); }
}
std::vector<World::RoadRail> World::addRoadRails() { // a barrier along each protected road edge, in pieces of about 4 m, open wherever another road or a railway lies. Returns which piece of road each belongs to
  std::vector<RoadRail> out; const auto& N = *net; const float MAXL = 4.2f;
  auto outward = [](const Track& t, int i, float sd) { // where a mouth widens in the inside of a sharp corner, the edge seen from one point lies on the road seen from the next: there the barrier moves out until it is clear of both, or is left out
    const auto& A = t.at(i); const float d = A.hw + t.railAt(i); for (float o = 0; o < 1.6f; o += .1f) { const f3 p = A.p + A.r * (sd * (d + o)); bool clear = true; for (float s = -8; s <= 8 && clear; s += 1) { const float at = A.s + s; if (!t.closed && (at < 0 || at > t.length)) continue; auto h = t.sample(at); const f3 e = p - h.p; clear = fabsf(simd_dot(e, h.t)) > .8f || fabsf(simd_dot(e, h.r)) > h.hw - .1f; } if (clear) return o; } return -1.f; };
  auto shuts = [](const Track& t, f3 a, f3 b) { // a piece on the inside of such a corner that crosses the line on which its own road ends
    if (!t.closed) for (const auto* q : {&t.a.front(), &t.a.back()}) { const float u = simd_dot(a - q->p, q->t), v = simd_dot(b - q->p, q->t); if (u * v < 0 && fabsf(simd_dot(a + (b - a) * (u / (u - v)) - q->p, q->r)) < q->hw) return true; } return false; };
  for (int q = 0; q < int(N.r.size()); q++) { const Track& t = N.r[size_t(q)]; if (!t.drivable()) continue;
    for (int i = 0; i < t.segments(); i++) { const auto &A = t.at(i), &B = t.at(i + 1); float L = simd_length(B.p - A.p); int n = std::max(1, int(ceilf(L / MAXL)));
      for (int k = 0; k < 2; k++) { if ((!A.rail[k] || !B.rail[k]) && !t.fast()) continue; float sd = k ? 1 : -1; const float oa = outward(t, i, sd), ob = outward(t, i + 1, sd); if (oa < 0 || ob < 0) continue; f3 a0 = A.p + A.r * (sd * (A.hw + t.railAt(i) + oa)), b0 = B.p + B.r * (sd * (B.hw + t.railAt(i + 1) + ob)); bool deck = A.elevated || A.tunnel || B.elevated || B.tunnel; for (auto& e : t.end) if (!deck && e.type == RoadEnd::MERGE && e.host >= 0) { auto h = N.r[size_t(e.host)].nearest(A.p.x, A.p.z); deck = h.elevated && fabsf(h.p.y - A.p.y) < 2 && hypotf(h.p.x - A.p.x, h.p.z - A.p.z) < h.hw + A.hw + 4; } // beside a motorway's bridge the ramp is on it too
        for (int j = 0; j < n; j++) { float u0 = float(j) / n, u1 = float(j + 1) / n; f3 a = a0 + (b0 - a0) * u0, b = a0 + (b0 - a0) * u1; if (shuts(t, a, b) || N.covers(a.x, a.z, a.y, q, .25f) >= 0 || N.covers(b.x, b.z, b.y, q, .25f) >= 0 || N.covers(a.x, a.z, a.y, -1, .6f, true) >= 0 || N.covers(b.x, b.z, b.y, -1, .6f, true) >= 0) continue;
          out.push_back({int(rails.size()), q, i, u0, u1, k, oa, ob}); rails.push_back({V2(a.x, a.z), V2(b.x, b.z), a.y, b.y, std::max(t.railHeight(A), t.railHeight(B))}); if (!deck && !A.guard[k]) { rails.back().stuff = STEEL; rails.back().strength = 4; } } } } }
  for (auto& t : N.r) if (t.drivable() && !t.closed) for (int e = 0; e < 2; e++) if (t.end[e].type >= RoadEnd::DEAD) { const auto& q = e ? t.a.back() : t.a.front(); f3 w = q.r * (q.hw + 1), c = q.p + q.t * (e ? .6f : -.6f); const int n = std::max(2, int(q.hw + 1)), me = int(&t - N.r.data()); for (int k = 0; k < n; k++) { f3 a = c + w * (2.f * k / n - 1), b = c + w * (2.f * (k + 1) / n - 1), m = (a + b) * .5f; if (N.covers(m.x, m.z, m.y, me, .8f) < 0) rails.push_back({V2(a.x, a.z), V2(b.x, b.z), c.y, c.y, 1.1f}); } } // nothing beyond: a wall across the end
  return out; } // bridges, tunnels and steep drops have concrete, everything else a rail that gives way
void World::buildGrid() {
  grid.assign(size_t(GW) * GH, {}); railGrid.assign(size_t(GW) * GH, {});
  auto fill = [&](std::vector<std::vector<int>>& g, float x0, float x1, float z0, float z1, int i) { for (int b = std::max(0, int(floorf((z0 - LAND_Z0) / GC))); b <= std::min(GH - 1, int(floorf((z1 - LAND_Z0) / GC))); b++) for (int a = std::max(0, int(floorf((x0 - LAND_X0) / GC))); a <= std::min(GW - 1, int(floorf((x1 - LAND_X0) / GC))); a++) g[size_t(b * GW + a)].push_back(i); };
  for (int i = 0; i < int(cols.size()); i++) { auto& c = cols[size_t(i)]; f2 z = V2(-c.ax.y, c.ax.x); float ex = fabsf(c.ax.x) * c.h.x + fabsf(z.x) * c.h.y + 3, ez = fabsf(c.ax.y) * c.h.x + fabsf(z.y) * c.h.y + 3; fill(grid, c.c.x - ex, c.c.x + ex, c.c.y - ez, c.c.y + ez, i); }
  for (int i = 0; i < int(rails.size()); i++) { auto& q = rails[size_t(i)]; fill(railGrid, std::min(q.a.x, q.b.x) - 3, std::max(q.a.x, q.b.x) + 3, std::min(q.a.y, q.b.y) - 3, std::max(q.a.y, q.b.y) + 3, i); }
}
// Tyre force against combined slip, 1 at the peak. Past the peak it levels off at about 83 %, so a slide stays catchable.
static float tyreCurve(float s) { return sinf(1.38f * atanf(2.17f * s)); }
constexpr float PEAK_ALPHA_F = .125f, PEAK_ALPHA_R = .115f, PEAK_KAPPA = .10f, RELAX = .32f; // tan(slip angle) and slip ratio at peak grip, relaxation length in metres
constexpr float HAND = .15f; // how much slower than the road the handbrake turns the rear wheels
constexpr float SPRING_F = 52000, SPRING_R = 50000, BUMP = 3900, REBOUND = 6200, ARB_F = 24000, ARB_R = 17000;
const CarType CARS[CAR_TYPES] = {
  {"KUROGANE GT", "3.0 twin-turbo six behind the rear axle, four-wheel drive", 0, ENG_TURBO6, 1, {1420, 1, 1.16f, .62f, {.93f, .65f, 2.11f}, 1.23f, 1.23f, .78f, .32f, 1.11f, .53f}},
  {"TENRAI V10", "5.2 V10 behind the seats, rear-biased four-wheel drive", 1, ENG_V10, 1.12f, {1390, 1.16f, 1.22f, .62f, {.97f, .58f, 2.26f}, 1.30f, 1.30f, .82f, .22f, 1.12f, .55f}},
  {"MIKAZUKI RS", "4.0 twin-turbo V8 in a wide estate, four-wheel drive", 2, ENG_V8, 1.10f, {1640, 1.12f, 1.15f, .62f, {.98f, .72f, 2.39f}, 1.45f, 1.45f, .82f, .40f, 1.13f, .57f}},
  {"RAIJIN V8", "4.4 V8, a sports car on stilts, four-wheel drive", 3, ENG_V8, .92f, {1820, 1.16f, 1.12f, .62f, {1.0f, .77f, 2.34f}, 1.45f, 1.45f, .84f, .34f, 1.14f, .66f}},
  {"HOKUTO X9", "3.0 straight six, a large and quiet way to travel", 4, ENG_TURBO6, .86f, {1980, 1.02f, 1.06f, .62f, {1.0f, .90f, 2.44f}, 1.51f, 1.51f, .84f, .40f, 1.11f, .74f}},
  {"SHIRANUI E", "two electric motors, one on each axle", 5, ENG_ELECTRIC, 1, {1780, 1.12f, 1.15f, .62f, {.96f, .71f, 2.42f}, 1.46f, 1.46f, .81f, .42f, 1.13f, .80f}},
  {"KOBAKO", "0.66 turbo three, a kei car for narrow streets", 6, ENG_KEI3, .97f, {820, .20f, .98f, .66f, {.74f, .85f, 1.70f}, 1.13f, 1.13f, .64f, .50f, 1.14f, .50f}},
  {"SHIROGANE", "3.0 turbo straight six in a stately saloon, rear-wheel drive", 7, ENG_TURBO6, .90f, {1700, .92f, 1.09f, .62f, {.93f, .72f, 2.46f}, 1.47f, 1.47f, .81f, 0, 1.12f, .50f}, 2},
  {"HAYATE 1.7", "a tired family hatchback on paper; new turbo, new gearbox, four-wheel drive", 8, ENG_DIESEL, .55f, {1240, .86f, 1.15f, .62f, {.855f, .70f, 2.05f}, 1.30f, 1.30f, .74f, .40f, 1.13f, .44f}, 8},
  {"TSUBAME C", "seven seats, five suitcases and far more power than it shows, four-wheel drive", 9, ENG_DIESEL, .58f, {1700, 1.17f, 1.15f, .62f, {.94f, .82f, 2.33f}, 1.38f, 1.38f, .79f, .44f, 1.13f, .63f}, 2}};
float motorNote(const Car& c, int type) { return CARS[type].engine == ENG_ELECTRIC ? 600 + 105 * fabsf(c.speed()) : c.rpm * CARS[type].revs; } // an electric motor has one gear and follows the road
void World::stepCar(Car& c, float dt) {
  f3 up = c.up(), fw = c.fwd(), rt = c.right(), F = V3(0, -G * c.spec.mass, 0), T = V3(0, 0, 0);
  float vf = simd_dot(c.v, fw), sp = simd_length(c.v), av = fabsf(vf), vr = simd_dot(c.v, rt); const bool sim = !c.assist, drift = sim && c.drift; const float hand = c.in.handbrake ? std::max(c.in.pull, sim && c.in.pull > 0 ? 0.f : 1.f) : sim ? c.in.pull : 0; const bool hb = sim ? hand > .06f : c.in.handbrake; const float LOCK = c.spec.steerLock * (drift ? 1.35f : 1);
  // Steering. The wheels are aimed relative to where the front axle is actually travelling, so full input always asks for the
  // slip angle where the tyre grips best, at any speed. It also gives the counter-steer a real car's caster provides.
  float target = c.in.steer, back = fabsf(target) < fabsf(c.steer) || target * c.steer < 0 ? 1 : 0, rate = back ? 6.5f : lerpf(5.0f, hb ? 3.5f : 1.55f, smooth01(8, 52, av));
  if (!c.in.wheel) c.steer += clampf(target - c.steer, -rate * dt, rate * dt); if (c.in.wheel) c.steer += clampf(target - c.steer, -14 * dt, 14 * dt); static constexpr float FOLLOW[2] = {.62f, 1.f}, RANGE[2] = {1.50f, 1.02f};
  float vfr = vr + simd_dot(simd_cross(c.w, fw * c.spec.wbF), rt); c.axleAngle = vf > 1 ? atan2f(vfr, vf) * smooth01(1, 5, vf) : 0;
  c.slipRange = lerpf(LOCK, PEAK_ALPHA_F * RANGE[c.assist] + .01f, smooth01(2.5f, 15, av));
  const float body = vf > 3 ? atan2f(vr, vf) : 0; c.slideV += (clampf((body - c.slideA) / dt, -6, 6) - c.slideV) * std::min(1.f, 25 * dt); c.slideA = body; c.slideT = hb ? 4 : std::max(0.f, c.slideT - dt);
  const float ease = c.assist && !hb ? .34f * std::min(1.f, c.slideT) * smooth01(.10f, .30f, fabsf(body)) * smooth01(3, 8, av) : 0; // after a slide on the handbrake the wheel also works against the growth of the angle, or holding opposite lock would throw the car round the other way
  float want = clampf(c.axleAngle * FOLLOW[c.assist] + c.slideV * ease + c.steer * c.slipRange, -LOCK, LOCK); if (c.in.wheel) want = c.steer * LOCK; // a real wheel turns the front wheels and nothing else does: what the tyres have to say comes back as force
  float st = c.wh[0].steer; st += clampf(want - st, -(c.in.wheel ? 9.f : 5.5f) * dt, (c.in.wheel ? 9.f : 5.5f) * dt);

  // Drivetrain. An automatic turns round by itself when one keeps braking at a standstill; in a manual the driver chooses.
  float thr = c.in.throttle, brk = c.in.brake; const float betaR = av > 8 && vf > 0 ? atan2f(vr - simd_dot(simd_cross(c.w, fw * c.spec.wbR), rt), vf) : 0; c.reversing = c.manual && c.gear < 0; // betaR: travel direction at the rear axle = rear slip angle
  if (!c.manual) { c.gear = std::max(c.gear, 1); c.shift = 0; if (vf < 1.5f && brk > 0.1f && thr < 0.1f) { c.reversing = true; thr = brk; brk = 0; } else if (vf < -1.0f && thr > 0.1f) { brk = thr; thr = 0; } }
  c.braking = brk > .1f; float ratio = (c.reversing ? -3.2f : gearRatio(c.gear)) * FINAL, driveF = drift ? 0 : c.spec.driveF, share[2] = {driveF / 2, (1 - driveF) / 2}; const float ms = c.spec.mass / 1420; // springs, dampers, brakes and inertia are scaled to the weight they carry
  float drv = (c.wh[0].omega + c.wh[1].omega) * share[0] + (c.wh[2].omega + c.wh[3].omega) * share[1];
  float slipRpm = thr > 0.5f && av < 9 ? 3800 : IDLE; float wr = fabsf(drv * ratio) * 9.5493f, tr = std::max(wr, slipRpm);
  // The handbrake opens the clutch, as a driver's foot would: the engine keeps its revs instead of being held back by locked wheels, and gives them to the wheels when the clutch closes again.
  const bool open = hb || c.gear == 0; const float was = c.clutch; c.clutch = std::min(clampf(c.clutch + (open ? -14 : c.footClutch ? 30 : 5) * dt, 0, 1), 1 - smooth01(.15f, .75f, c.in.clutch)); const bool slips = c.clutch < 1 && was < 1;
  if (slips) { float goal = IDLE + thr * (REDLINE + 150 - IDLE); c.rpm += clampf(goal - c.rpm, -6500 * dt, 15000 * dt) * (1 - c.clutch) + (tr - c.rpm) * std::min(1.f, dt * 16 * c.clutch); if (c.rpm > REDLINE) c.rpm -= 260; }
  else c.rpm += (tr - c.rpm) * std::min(1.f, dt * (c.shiftT > 0 ? 12 : 28)); c.rpm = std::min(c.rpm, REDLINE + 100);
  if (c.shiftT > 0) c.shiftT -= dt; else if (c.manual) {
    if (c.shift || (c.gate > -2 && c.gate != c.gear)) { const int to = c.gate > -2 ? c.gate : c.gear + (c.shift > 0 ? 1 : -1); c.shift = 0; if (to >= -1 && to <= 6 && (!c.footClutch || !to || c.in.clutch > .5f)) { const float after = av / Car::R * fabsf(gearRatio(to)) * FINAL * 9.5493f; if (to == 0 ? av < 6 || c.gate > -2 : to < 0 ? vf < 2 : (c.gear > 0 || vf > -2) && after < REDLINE + 250) { c.gear = to; c.shiftT = .12f; } } } } // a gear that would tear the engine apart is refused
  else if (!c.reversing) {
    const bool slide = hb || fabsf(betaR) > .3f; float vrpm = (slide ? sp : std::max(vf, 0.f)) / Car::R * GEARS[c.gear] * FINAL * 9.5493f; // road-speed rpm, so wheelspin does not trigger shifts; in a slide the gear stays
    if (vrpm > 7350 && c.gear < 6) { c.gear++; c.shiftT = 0.13f; }
    else if (c.gear > 1 && vrpm * GEARS[c.gear - 1] / GEARS[c.gear] < (slide ? 3000 : brk > 0.1f ? 6500 : 4700)) { c.gear--; c.shiftT = 0.09f; } }
  if (CARS[c.model].engine == ENG_ELECTRIC) c.shiftT = 0; // its gears are only a table of forces: the pull never breaks off
  // Nitrous oxide: more oxygen for as long as the bottle flows, four seconds. It fills again slowly once closed, and an empty one has to recover first.
  const bool flow = c.in.nitro && thr > .4f && !c.nitroDry && !c.reversing && c.gear > 0 && c.clutch > .9f && c.rpm > 2400; c.boost += clampf((flow ? 1.f : 0.f) - c.boost, -6 * dt, 4 * dt);
  if (flow) { c.nitro -= dt / 4; c.nitroT = 2.5f; if (c.nitro <= 0) { c.nitro = 0; c.nitroDry = true; } } else if ((c.nitroT -= dt) <= 0) { c.nitroT = 0; c.nitro = std::min(1.f, c.nitro + dt / 22); if (c.nitro > .3f) c.nitroDry = false; }
  // The push builds up over half a second or so instead of being there at once, half a pedal is less than half the power, and a strong engine gives the low gears less than full torque, as fast road cars do it.
  c.gas += clampf(thr * (.45f + .55f * thr) - c.gas, -8 * dt, (sim ? 4.5f : 2.2f) * dt); static constexpr float PART[7] = {.60f, .60f, .74f, .84f, .92f, 1, 1}; const float pull = c.spec.power * lerpf(1, PART[std::clamp(c.gear, 0, 6)], smooth01(-.2f, .7f, c.spec.power)) * (1 + .38f * c.boost);
  float te = c.shiftT > 0 ? 0 : engineTorque(c.rpm) * c.gas * pull; if (slips) te = c.shiftT > 0 ? 0 : c.clutch * pull * (c.rpm > wr + 250 ? lerpf(120, 640, c.gas) : engineTorque(c.rpm) * c.gas); c.engineLoad = c.shiftT > 0 ? 0 : thr;
  float engBrake = thr < 0.05f && av > 2 ? 42.f * c.clutch : 0.f;
  float axle = te * ratio * 0.8f - (vf > 0 ? 1 : -1) * engBrake * fabsf(ratio);

  // Stability control works through the brakes and throttle, as in a road car. It never adds a force of its own.
  float esc[4] = {}; if (const float most = .11f; !sim && !hb && fabsf(betaR) > most) { float over = fabsf(betaR) - most; axle *= clampf(1 - over * 9, .15f, 1); esc[betaR > 0 ? 1 : 0] = std::min(over * 9000, 1500.f); }

  float comp[4], load[4]; f3 gn[4], grip = V3(0, 0, 0);
  for (int i = 0; i < 4; i++) { Wheel& w = c.wh[i]; f3 hub = c.p + simd_act(c.q, w.local); bool road = false; int rd = -1; float gy = net->ground(hub.x, hub.z, hub.y, &gn[i], &road, &rd); if (i == 0) c.road = rd; if (w.contact) gy = std::min(gy, w.gy + (av * .8f + .8f) * dt); w.gy = gy; // a tyre rolls up an edge, it does not jump onto it
    w.dirt = road && rd >= 0 && net->r[size_t(rd)].dirt; w.road = road && !w.dirt; float stat = 1420 * G / 4 / (i < 2 ? SPRING_F : SPRING_R); comp[i] = (gy + Car::R - hub.y) * gn[i].y / std::max(0.4f, simd_dot(up, gn[i])) + stat; w.contact = comp[i] > 0; w.cp = hub - up * Car::R; }
  for (int i = 0; i < 4; i++) { Wheel& w = c.wh[i]; float K = i < 2 ? SPRING_F : SPRING_R; load[i] = 0;
    if (w.contact) { f3 vp = c.v + simd_cross(c.w, w.cp - c.p); float cv = -simd_dot(vp, gn[i]), arb = (comp[i] - comp[i ^ 1]) * (i < 2 ? ARB_F : ARB_R);
      float f = K * comp[i] + (cv > 0 ? BUMP : REBOUND) * cv + arb; if (comp[i] > 0.17f) f += 260000 * (comp[i] - 0.17f); load[i] = clampf(f * ms, 0, 26000 * ms); }
    w.load = load[i]; w.comp = clampf(comp[i] - 1420 * G / 4 / K, -0.09f, 0.10f); }
  float lsd[4] = {}; for (int a = 0; a < 4; a += 2) { const float d = c.wh[a].omega - c.wh[a + 1].omega, most = a ? drift ? 250 + fabsf(axle) * .45f : 70 + fabsf(axle) * .22f : 40, k = clampf(d * std::min(55 * most, (1.5f + .03f * fabsf(ratio)) / (4 * dt)), -most, most); lsd[a] = -k; lsd[a + 1] = k; } // limited-slip differentials. No more in one step than halves the difference, or the two wheels overshoot each other for ever and lose their grip
  float align = 0; for (int i = 0; i < 4; i++) {
    Wheel& w = c.wh[i]; bool front = i < 2; w.steer = front ? st : 0; f3 wf = simd_act(simd_quaternion(-w.steer, up), fw);
    float drive = axle * share[front ? 0 : 1] + (w.contact ? lsd[i] : 0), I = 1.5f + .03f * fabsf(ratio);
    float bt = (brk * (front ? 2900.f : 1750.f) + esc[i]) * ms; if (sim && hb && !front) { bt += 4200 * hand * ms; drive = 0; } /* locks the wheels if it is pulled hard, and locked tyres hold nothing sideways */ else if (hb && !front) { bt += 4200 * ms; drive = 0; const float HOLD = HAND * (1 - .65f * thr); const float sx = (w.omega * Car::R - vf) / std::max(av, 3.5f); bt *= lerpf(1, clampf(1 - (-sx - HOLD) * 6, 0, 1), smooth01(5, 9, av)); } // drags the rear tyres instead of locking them: they keep some hold sideways, so the tail comes round at a pace one can follow. The throttle eases the drag, which carries the slide on
    float fx = 0, fy = 0;
    if (w.contact) {
      f3 n = gn[i]; wf = norm(wf - n * simd_dot(wf, n)); f3 wr2 = simd_cross(wf, n), vp = c.v + simd_cross(c.w, w.cp - c.p); float vx = simd_dot(vp, wf), vy = simd_dot(vp, wr2);
      float sx = (w.omega * Car::R - vx) / std::max(fabsf(vx), 3.5f);
      w.lag += dt * (-vy - fabsf(vx) * w.lag) / (RELAX + fabsf(vx) * dt); w.lag = clampf(w.lag, -1.6f, 1.6f); float ta = lerpf(-vy / std::max(fabsf(vx), 3.5f), w.lag, smooth01(3, 8, av)); // the tread needs a little distance to build side force
      if (c.assist > 0 && drive * w.omega > 0 && fabsf(sx) > .11f && !hb) drive *= clampf(1 - (fabsf(sx) - .11f) * 8, .05f, 1);           // traction control
      if (c.abs && bt > 0 && sx < 0 && !(hb && !front)) { const float turn = std::min(1.f, std::max(fabsf(ta) / PEAK_ALPHA_F, fabsf(c.steer) * smooth01(3, 9, av))), slip = lerpf(.075f, .032f, turn); bt *= clampf(1 - (-sx - slip) * 16 * clampf(av / 14, .25f, 1), 0, 1); } // anti-lock brakes hold each wheel just below its peak, and further below it in a bend: what is not spent on braking steers the car
      const float Fz0 = c.spec.mass * G / 4; float mu = c.spec.grip * (1.10f - .10f * wetness) * (w.road ? 1.f : w.dirt ? .80f : .66f) * clampf(1.05f - .085f * load[i] / Fz0, .72f, 1.03f) * (front ? 1.0f : 1.055f);
      float nx = sx / PEAK_KAPPA, ny = ta / (front ? PEAK_ALPHA_F : PEAK_ALPHA_R), s = sqrtf(nx * nx + ny * ny) + 1e-5f, D = mu * load[i], m = D * tyreCurve(s) / s; fx = m * nx * (sx < 0 && !hb ? lerpf(1, c.spec.brake, brk) : 1); fy = m * ny;
      if (fabsf(vx) < 3.5f && fabsf(vy) < 3.5f) { float hold = clampf(-vy * c.spec.mass * 6, -D, D); fy = lerpf(hold, fy, smooth01(2, 3.5f, fabsf(vx))); } // static friction at crawling speed
      if (!w.road) fx -= clampf(vx * 40, -1, 1) * load[i] * (w.dirt ? .012f : .035f); // soft ground drags
      w.slip = clampf((s - 1.05f) * .55f, 0, 1) * std::min(1.f, sp / 6 + fabsf(w.omega * Car::R) / 12); w.slipAngle = ta; if (front) align -= fy * (.030f + .045f * clampf(1 - fabsf(ny), -.15f, 1)) * cosf(w.steer); // the side force stands behind the middle of the tread, less and less as the tyre begins to slide: that is why the steering goes light at the limit
      f3 f = n * load[i] + wf * fx + wr2 * fy; F += f; grip += wf * fx + wr2 * fy; f3 lever = w.cp - c.p; T += simd_cross(lever, n * load[i] + wf * fx) + simd_cross(lever + up * (Car::COM * 0.30f), wr2 * fy);
    } else { w.slip = 0; w.lag = 0; }
    float dw = (drive - fx * Car::R) / I * dt; w.omega += dw;
    float bw = (bt + 6) / I * dt; w.omega = fabsf(w.omega) <= bw ? 0 : w.omega - copysignf(bw, w.omega);
    if (w.contact && bt < 1 && av < 4 && thr < 0.05f) w.omega = lerpf(w.omega, vf / Car::R, std::min(1.f, dt * 60)); // keep the explicit integrator from overshooting past the no-slip speed
    w.angle = fmodf(w.angle + w.omega * dt, 2 * PI);
  }
  c.align += (align - c.align) * std::min(1.f, 60 * dt); int nc = 0; for (auto& w : c.wh) nc += w.contact;
  // The first second of a slide on the handbrake belongs to the slide: the car swings sideways and goes on the way it was going, and only then do the tyres bend its path into the turn.
  c.carry = sim ? 0 : hb || (c.carry > 0 && fabsf(body) > .16f) ? c.carry + dt : 0;
  if (c.carry > 0 && nc >= 3 && vf > 2) { const f3 way = norm(c.v), aside = simd_cross(way, up); const float k = smooth01(7, 13, sp) * (1 - smooth01(.6f, 1.85f, c.carry)); F -= aside * (simd_dot(grip, aside) * .80f * k) + way * (std::min(simd_dot(grip, way), 0.f) * .35f * k * (1 - brk)); }
  F += -c.v * sp * (c.spec.drag * (1 + (nc && !c.reversing ? .7f * brk : 0)) * (1 - .45f * c.tow)); /* the rear wing stands up under braking */ if (sp > 0.2f && nc) F += -norm(c.v) * 0.011f * c.spec.mass * G; if (nc) F += -up * (1.05f * (1 - .25f * c.tow) * vf * vf);
  if (nc >= 3) T += -up * simd_dot(c.w, up) * (sim ? 90.f : hb ? 1000.f : 700.f) * ms; // tyre scrub damping, most of all from tyres dragged by the handbrake
  if (!sim && hb && nc >= 3 && vf > 4) { // In a slide on the handbrake the wheel sets how far the tail hangs out: more lock, more angle; straight, it comes back into line; the other way, it swings over. No stronger than the front tyres could do it.
    const float beta = atan2f(vr, vf), aim = -c.steer * .52f, path = simd_dot(simd_cross(c.v, F), up) / (c.spec.mass * sp * sp), turn = simd_dot(c.w, up) - path; // turn: how fast the nose swings away from the direction of travel
    const float push = ((aim - beta) * 3.4f - turn) * 11000, most = push * beta < 0 ? 9000 : 5000; T += up * (clampf(push, -most, most) * smooth01(4, 9, vf) * ms); }
  if (!nc) T += -c.w * 500 * ms;
  // Water holds the car back the more of it is under, and carries most of its weight, so it floats and paddles on for some seconds, fills up and goes down. The pull has a limit, so that driving in is no crash.
  c.wade = 0; c.soak = std::max(0.f, c.soak - dt * .12f); if (c.p.y < LAKE_Y + 1) if (const float deep = waterAt(c.p) - (c.p.y - Car::COM); deep > 0) { c.wade = std::min(1.f, deep / (c.spec.half.y * 2)); c.soak = std::min(1.f, c.soak + dt * (.12f + .09f * smooth01(.45f, .6f, c.wade))); const float m = c.spec.mass; f3 flat = V3(c.v.x, 0, c.v.z); const float s = simd_length(flat); if (s > .05f) F -= flat / s * std::min(m * (8 + 8 * c.wade), (150 * s * s + 100 * s) * c.wade); F += norm(V3(c.fwd().x, 0, c.fwd().z)) * ((c.reversing ? -.7f : 1.f) * thr * c.clutch * m * 3.4f * c.wade); /* the turning wheels paddle: about 18 km/h */ F.y += m * G * (.86f * (1 - .5f * c.soak * c.soak) * std::min(1.f, c.wade * 1.3f) + std::min(1.f, s * s * .006f) * c.wade) - clampf(c.v.y * 9 * m * std::min(1.f, c.wade * 3), -m * 45, m * 45); T -= c.w * (1500 * ms * c.wade); }
  c.v += F / c.spec.mass * dt;
  f3 I = c.inertia(), lw = simd_act(simd_inverse(c.q), c.w), lt = simd_act(simd_inverse(c.q), T); lw += (lt - simd_cross(lw, I * lw)) / I * dt; c.w = simd_act(c.q, lw);
  c.w *= 1 - 0.12f * dt; float wl = simd_length(c.w); if (wl > 9) { c.w *= 9 / wl; wl = 9; }
  if (sp < 0.25f && thr < 0.02f && nc == 4) { c.v *= 1 - std::min(1.f, 12 * dt); c.w *= 1 - std::min(1.f, 12 * dt); }
  c.p += c.v * dt; if (wl > 1e-6f) c.q = simd_normalize(simd_mul(simd_quaternion(wl * dt, c.w / wl), c.q));
  collideGround(c); if (up.y < 0.55f) { f3 ax = simd_cross(up, V3(0, 1, 0)); c.w += ax * 9 * dt; }
}
void World::collideGround(Car& c) { // body corners against the road, slopes and banks
  f3 n; float gy = net->ground(c.p.x, c.p.z, c.p.y, &n); if (c.p.y < gy + .30f) { c.p.y = std::min(gy + .30f, c.p.y + .03f); float vn = simd_dot(c.v, n); if (vn < 0) c.v -= n * vn; } // lifted out gently and without a bounce
  f3 h = c.spec.half; for (int k = 0; k < 8; k++) { f3 l = V3(k & 1 ? h.x : -h.x, k & 4 ? .82f : -.26f, k & 2 ? h.z : -h.z); if (k & 4) l.z *= .45f; f3 q = c.p + simd_act(c.q, l); if (q.y > c.p.y + .6f && c.up().y > .5f) continue; float g = net->ground(q.x, q.z, std::max(q.y, c.p.y - .3f), &n); float dep = (g - q.y) * n.y; if (dep > .005f) contact(c, nullptr, q, n, std::min(dep, .08f), .05f); }
}
void World::contact(Car& a, Car* b, f3 cp, f3 n, float depth, float bounce) { // n points from the obstacle toward a
  auto imass = [](const Car& c, f3 r, f3 d) { f3 I = c.inertia(); f3 t = simd_act(simd_inverse(c.q), simd_cross(r, d)) / I; return 1 / c.spec.mass + simd_dot(simd_cross(simd_act(c.q, t), r), d); };
  auto push = [](Car& c, f3 r, f3 J) { c.v += J / c.spec.mass; f3 I = c.inertia(); c.w += simd_act(c.q, simd_act(simd_inverse(c.q), simd_cross(r, J)) / I); };
  f3 ra = cp - a.p, rb = b ? cp - b->p : V3(0, 0, 0); ra.y *= 0.25f; rb.y *= 0.25f; // act near the CoM so hits spin the car rather than flip it
  f3 rv = a.v + simd_cross(a.w, ra); if (b) rv -= b->v + simd_cross(b->w, rb);
  float vn = simd_dot(rv, n), share = b ? 0.5f : 1; a.p += n * depth * share; if (b) b->p -= n * depth * share;
  if (vn >= 0) return;
  float k = imass(a, ra, n) + (b ? imass(*b, rb, n) : 0), j = -(1 + (vn < -1.5f ? bounce * (1 - .85f * smooth01(12, 45, -vn)) : 0)) * vn / k; /* the harder the hit, the more is spent on crumpling instead of bouncing back */ f3 J = n * j;
  f3 tv = rv - n * vn; float tl = simd_length(tv); if (tl > 0.05f) { f3 t = tv / tl; float kt = imass(a, ra, t) + (b ? imass(*b, rb, t) : 0); J -= t * std::min((b ? .16f : .10f) * j, tl / kt); }
  push(a, ra, J); if (b) push(*b, rb, -J);
  auto note = [&](Car& c, f3 nn) { float e = -vn; if (e > c.impact) { c.impact = e; c.impactP = cp; c.impactN = nn; } c.crash = std::max(c.crash, b ? e / 2 : e); if (tl > 3) c.scrape = std::max(c.scrape, std::min(1.f, tl / 25)); }; note(a, n); if (b) note(*b, -n);
}
// 2D separating-axis test of oriented boxes; returns depth>0 with the normal toward A.
static float sat(f2 ca, f2 xa, f2 ha, f2 cb, f2 xb, f2 hb, f2* N, f2* P) {
  f2 za = V2(-xa.y, xa.x), zb = V2(-xb.y, xb.x), d = ca - cb, ax[4] = {xa, za, xb, zb}; float best = 1e9f;
  for (auto a : ax) { float ra = fabsf(simd_dot(xa, a)) * ha.x + fabsf(simd_dot(za, a)) * ha.y, rb = fabsf(simd_dot(xb, a)) * hb.x + fabsf(simd_dot(zb, a)) * hb.y, s = simd_dot(d, a), o = ra + rb - fabsf(s); if (o <= 0) return 0; if (o < best) { best = o; *N = s < 0 ? -a : a; } }
  // contact point: average of corners of either box inside the other
  f2 sum = V2(0, 0); int n = 0; for (int k = 0; k < 4; k++) { float sx = k & 1 ? 1 : -1, sz = k & 2 ? 1 : -1; f2 q = ca + xa * ha.x * sx + za * ha.y * sz, l = q - cb; if (fabsf(simd_dot(l, xb)) <= hb.x + .02f && fabsf(simd_dot(l, zb)) <= hb.y + .02f) { sum += q; n++; }
    q = cb + xb * hb.x * sx + zb * hb.y * sz; l = q - ca; if (fabsf(simd_dot(l, xa)) <= ha.x + .02f && fabsf(simd_dot(l, za)) <= ha.y + .02f) { sum += q; n++; } }
  *P = n ? sum / n : ca - *N * std::min(ha.x, ha.y); return best;
}
// A hard enough hit breaks things instead of stopping the car. It costs some speed and a little direction, never all of it.
bool World::smash(Car& c, int i, bool rail, f3 at, f3 n, bool pinned) {
  float need = rail ? rails[size_t(i)].strength : cols[size_t(i)].strength; if (need <= 0) return false; const uint8_t stuff = rail ? rails[size_t(i)].stuff : cols[size_t(i)].stuff; float vn = -simd_dot(c.v, n), sp = simd_length(c.v), heavy = clampf(sqrtf(1420 / c.spec.mass), .6f, 1.5f); if (pinned) c.pushN = n; else pinned = stuff == STEEL && clock < c.pushLast && simd_dot(n, c.pushN) > .7f; /* once out of the gap between two rails, the next pieces on that side let it through too */ bool leaning = pinned; if (stuff == STEEL && &c == cars.data() && c.in.steer * -simd_dot(c.right(), n) > .5f && sp > 6) { if (clock - c.pushLast > .15f) c.pushFrom = clock; c.pushLast = clock; leaning = clock - c.pushFrom > .30f; } // the player can also force a rail by steering into it
  if (stuff == STEEL && (&c != cars.data() || c.computer)) return false; const float fast = smooth01(22, 50, sp); if (stuff == STEEL) need *= 1 - .75f * fast; // at speed a guard rail gives way to the player at a touch and hardly holds the car. It always holds the computer's drivers, or a race would lose them through the gaps
  if (!leaning && (vn < need * heavy || (stuff == STEEL && vn < sp * lerpf(.13f, .02f, fast)))) return false; if (leaning) c.pushLast = clock + .8f; /* the next pieces of the same rail are not held up anew */ const float real = std::max(vn, 0.f); vn = std::max(vn, leaning ? 3.f : 0.f);
  float loss = std::min(vn * .8f, (stuff == WOODY ? .9f + need * .30f : stuff == MASONRY ? .9f : stuff == STEEL ? 1.3f : stuff == ROCK ? .7f + need * .25f : stuff == ARM || stuff == PANEL ? .4f : 1.6f) * heavy * heavy) * (stuff == STEEL || stuff == POLE ? 1 - .75f * fast : 1); f3 r = at - c.p; if (leaning) loss = pinned ? std::min(0.f, real - 2.5f) : std::min(loss, real * .5f); /* one that is forced lets the car through; pushed back it would stay between the two */ c.v += n * loss; c.w.y += clampf(simd_cross(r, n).y * loss * .10f, -.35f, .35f); breaks.push_back({i, rail ? rails[size_t(i)].prop : cols[size_t(i)].prop, rail, stuff, at, c.v, -n, vn, int(&c - cars.data())});
  (rail ? rails[size_t(i)].gone : cols[size_t(i)].gone) = true; broken.push_back({rail ? i + int(cols.size()) : i, clock}); if (!rail && cols[size_t(i)].prop >= 0) for (int g = 0; g < 9; g++) nearby(at.x + float(g % 3 - 1) * 4, at.z + float(g / 3 - 1) * 4, [&](const Collider& o) { if (o.prop == cols[size_t(i)].prop) { const int k = int(&o - cols.data()); cols[size_t(k)].gone = true; broken.push_back({k, clock}); } }); return true; } // a sign on two posts goes down with both
void World::mend(f3 at, float range, std::vector<int>* shown, f3 look) { // puts back what was broken long enough ago, as soon as it is out of sight
  for (size_t k = 0; k < broken.size();) { int i = broken[k].first, nc = int(cols.size()); bool rail = i >= nc; f2 p = rail ? rails[size_t(i - nc)].a : cols[size_t(i)].c; bool keep = range > 0 && (clock - broken[k].second < MEND || simd_distance(p, V2(at.x, at.z)) < range * (simd_dot(p - V2(at.x, at.z), V2(look.x, look.z)) > 0 ? 4 : 1)); if (range > 0 && !keep) for (auto& c : cars) keep |= simd_distance(p, V2(c.p.x, c.p.z)) < 7; if (keep) { k++; continue; } int prop = rail ? rails[size_t(i - nc)].prop : cols[size_t(i)].prop; (rail ? rails[size_t(i - nc)].gone : cols[size_t(i)].gone) = false; if (shown && prop != -1) shown->push_back(prop); broken[k] = broken.back(); broken.pop_back(); } }
void World::stepPieces(float dt) {
  for (auto& k : pieces) { k.life -= dt; if (k.rest) continue; f3 n; float g = net->ground(k.p.x, k.p.z, k.p.y + 1.2f, &n);
    if (k.tree) { float f = std::max(0.f, 1 - 2.2f * dt); k.v.x *= f; k.v.z *= f; k.p.x += k.v.x * dt; k.p.z += k.v.z * dt; k.p.y = net->ground(k.p.x, k.p.z, k.p.y + 1.2f) - .05f; float lay = PI / 2 - .10f + asinf(clampf(simd_dot(n, norm(simd_cross(k.axis, V3(0, 1, 0)))), -.7f, .7f)); k.fall += (1.9f * sinf(std::max(k.lean, .06f))) * dt; k.lean += k.fall * dt; if (k.lean > lay) { k.lean = lay; if (k.fall > .35f) k.fall *= -.22f; else { k.fall = 0; k.rest = simd_length(k.v) < .2f; } } k.q = simd_mul(simd_quaternion(k.lean, k.axis), simd_quaternion(k.yaw, V3(0, 1, 0))); continue; }
    k.v.y -= G * dt; k.p += k.v * dt; float wl = simd_length(k.w); if (wl > 1e-3f) k.q = simd_normalize(simd_mul(simd_quaternion(wl * dt, k.w / wl), k.q));
    f3 a = simd_act(k.q, V3(1, 0, 0)), b = simd_act(k.q, V3(0, 1, 0)), c = simd_act(k.q, V3(0, 0, 1)); float reach = fabsf(a.y) * k.half.x + fabsf(b.y) * k.half.y + fabsf(c.y) * k.half.z; if (k.p.y > g + reach) continue;
    k.p.y = g + reach; float vn = simd_dot(k.v, n); if (vn < 0) { k.v -= n * vn * 1.32f; if (vn < -1.5f) k.w = k.w * .7f + simd_cross(n, k.v) * .5f; } float f = std::max(0.f, 1 - 4.2f * dt); k.v.x *= f; k.v.z *= f; k.w *= std::max(0.f, 1 - 5 * dt);
    f3 flat = k.half.y <= k.half.x && k.half.y <= k.half.z ? b : k.half.x <= k.half.z ? a : c; if (flat.y < 0) flat = -flat; k.w += simd_cross(flat, n) * 42 * dt; if (simd_length(k.v) < .25f && simd_length(k.w) < .5f && flat.y > .9f) k.rest = true; }
  for (auto& c : cars) if (!c.parked) for (auto& k : pieces) if (!k.tree) { f3 d = k.p - c.p; if (simd_dot(d, d) > 9) continue; float lx = simd_dot(d, c.right()), lz = simd_dot(d, c.fwd()); if (fabsf(lx) < c.spec.half.x + .1f && fabsf(lz) < c.spec.half.z + .1f && fabsf(d.y) < .7f && simd_dot(c.v - k.v, d) > 1) { k.v = c.v * 1.05f + c.right() * (lx * 2) + V3(0, 2.2f, 0); k.w += V3(lz, lx, -lz) * 3; k.rest = false; } } // cars kick loose pieces along
  pieces.erase(std::remove_if(pieces.begin(), pieces.end(), [](const Piece& k) { return k.life <= 0; }), pieces.end()); }
void World::collideStatic(Car& c) {
  f3 r = c.right(), fw = c.fwd(); f2 x = simd_normalize(V2(r.x, r.z)), h = V2(c.spec.half.x, c.spec.half.z);
  nearby(c.p.x, c.p.z, [&](const Collider& o) { if (c.p.y - 0.35f > o.y1 || c.p.y + 0.8f < o.y0) return; f2 d = V2(c.p.x, c.p.z) - o.c; float R = o.h.x + o.h.y + 3; if (simd_dot(d, d) > R * R) return;
    f2 n, p; float dep = sat(V2(c.p.x, c.p.z), x, h, o.c, o.ax, o.h, &n, &p); if (dep <= 0) return;
    // A corner that only just catches the edge of a wall, post or building slides past it instead of stopping the car.
    f2 v = V2(c.v.x, c.v.z); float sp = simd_length(v); if (sp > 3 && simd_dot(n, v) < -.5f * sp) { f2 side = V2(-v.y, v.x) / sp, z = V2(-x.y, x.x), oz = V2(-o.ax.y, o.ax.x); float ra = fabsf(simd_dot(x, side)) * h.x + fabsf(simd_dot(z, side)) * h.y, rb = fabsf(simd_dot(o.ax, side)) * o.h.x + fabsf(simd_dot(oz, side)) * o.h.y, off = simd_dot(d, side), over = ra + rb - fabsf(off); if (over > 0 && over < .34f) { n = side * copysignf(1, off); dep = std::min(over, .05f); } }
    if (o.strength > 0 && smash(c, int(&o - cols.data()), false, V3(p.x, c.p.y, p.y), V3(n.x, 0, n.y))) return;
    contact(c, nullptr, V3(p.x, c.p.y, p.y), V3(n.x, 0, n.y), dep, o.bounce); });
  // Rails: points around the body against the chain. The deepest point at each end of the car gets one contact, so the car lines up with the rail and slides along it.
  struct Best { float d = 0; f2 n, p; int rail = -1; } best[4]; /* front and rear, each from the left and from the right */ f2 C = V2(c.p.x, c.p.z), F2 = simd_normalize(V2(fw.x, fw.z)); static constexpr float U[14][2] = {{-1, 1}, {1, 1}, {0, 1}, {-1, .68f}, {1, .68f}, {-1, .36f}, {1, .36f}, {-1, -.36f}, {1, -.36f}, {-1, -.68f}, {1, -.68f}, {-1, -1}, {1, -1}, {0, -1}};
  nearRails(c.p.x, c.p.z, [&](const Rail& o) { f2 e = o.b - o.a; float L2 = simd_dot(e, e); if (L2 < 1e-6f) return; float tc = simd_dot(C - o.a, e) / L2, reach = 3 / sqrtf(L2); if (tc < -reach || tc > 1 + reach) return; float y = lerpf(o.ya, o.yb, clampf(tc, 0, 1)); if (c.p.y > y + o.height + .25f || c.p.y < y - 1.6f) return;
    f2 n = V2(-e.y, e.x) / sqrtf(L2); float sc = simd_dot(C - o.a, n); if (sc < 0) { n = -n; sc = -sc; } if (sc > 3) return;
    for (int k = 0; k < 14; k++) { f2 p = C + x * (h.x * U[k][0]) + F2 * (h.y * U[k][1]); float t = simd_dot(p - o.a, e) / L2; if (t < 0 || t > 1) continue; float d = .05f - simd_dot(p - o.a, n); if (d > 0 && d < 2.4f && o.strength > 0 && smash(c, int(&o - rails.data()), true, V3(p.x, c.p.y, p.y), V3(n.x, 0, n.y))) return; Best& b = best[(k < 7 ? 0 : 1) + (simd_dot(n, x) > 0 ? 2 : 0)]; if (d > b.d && d < 2.4f) b = {d, n, p, int(&o - rails.data())}; } });
  // Two carriageways have a rail each, less than a car's width apart. A car between them was thrown from one to the other in every step. The one it moves or steers towards gives way.
  const f2 go = V2(c.v.x, c.v.z) + x * (c.in.steer * 6); for (auto& a : best) for (auto& b : best) if (a.d > 0 && b.d > 0 && simd_dot(a.n, b.n) < -.5f && simd_dot(go, a.n - b.n) <= 0) { Best& w = rails[size_t(a.rail)].strength > 0 ? a : b; if (smash(c, w.rail, true, V3(w.p.x, c.p.y, w.p.y), V3(w.n.x, 0, w.n.y), true)) w.d = 0; }
  for (auto& b : best) if (b.d = std::min(b.d, .04f); b.d > 0) /* eased out, never set aside in one jump */ contact(c, nullptr, V3(b.p.x, c.p.y, b.p.y), V3(b.n.x, 0, b.n.y), b.d, .06f);
}
void World::collideCars(Car& a, Car& b) {
  if (fabsf(a.p.y - b.p.y) > a.spec.half.y + b.spec.half.y) return; f2 d = V2(a.p.x - b.p.x, a.p.z - b.p.z); float reach = hypotf(a.spec.half.x, a.spec.half.z) + hypotf(b.spec.half.x, b.spec.half.z); if (simd_dot(d, d) > reach * reach) return;
  f3 ra = a.right(), rb = b.right(); f2 n, p; float dep = sat(V2(a.p.x, a.p.z), simd_normalize(V2(ra.x, ra.z)), V2(a.spec.half.x, a.spec.half.z), V2(b.p.x, b.p.z), simd_normalize(V2(rb.x, rb.z)), V2(b.spec.half.x, b.spec.half.z), &n, &p);
  if (dep > 0) contact(a, &b, V3(p.x, a.p.y, p.y), V3(n.x, 0, n.y), dep, 0.25f);
}
void World::stepCone(Cone& k, float dt) {
  for (auto& c : cars) { f3 d = k.p - c.p; if (simd_dot(d, d) > 9) continue; f3 r = c.right(), f = c.fwd(); float lx = simd_dot(d, r), lz = simd_dot(d, f), ex = c.spec.half.x + 0.18f, ez = c.spec.half.z + 0.18f;
    if (fabsf(lx) < ex && fabsf(lz) < ez && fabsf(d.y) < 1 && simd_length(c.v) > 0.3f) { f3 n = ex - fabsf(lx) < ez - fabsf(lz) ? r * copysignf(1, lx) : f * copysignf(1, lz); float dep = std::min(ex - fabsf(lx), ez - fabsf(lz)); k.p += n * dep; float vn = simd_dot(k.v - c.v, n);
      if (vn < 0) { k.awake = true; k.v += n * -vn * 1.25f + V3(0, std::min(4.f, -vn * 0.28f), 0); k.w += simd_cross(V3(0, 1, 0), n) * std::min(14.f, -vn * 1.4f) + V3(0, lx * 3, 0); } } }
  if (!k.awake) return;
  k.v.y -= G * dt; k.p += k.v * dt; float wl = simd_length(k.w); if (wl > 1e-4f) k.q = simd_normalize(simd_mul(simd_quaternion(wl * dt, k.w / wl), k.q));
  nearby(k.p.x, k.p.z, [&](const Collider& o) { if (k.p.y > o.y1 || k.p.y < o.y0) return; f2 z = V2(-o.ax.y, o.ax.x), d = V2(k.p.x, k.p.z) - o.c; float lx = simd_dot(d, o.ax), lz = simd_dot(d, z), px = o.h.x + .2f - fabsf(lx), pz = o.h.y + .2f - fabsf(lz); if (px <= 0 || pz <= 0) return;
    f2 n = px < pz ? o.ax * copysignf(1, lx) : z * copysignf(1, lz); float dep = std::min(px, pz); f3 N = V3(n.x, 0, n.y); k.p += N * dep; float vn = simd_dot(k.v, N); if (vn < 0) k.v -= N * vn * 1.4f; });
  f3 up = simd_act(k.q, V3(0, 1, 0)); float rest = 0.02f + 0.15f * (1 - fabsf(up.y)); float g = net->ground(k.p.x, k.p.z, k.p.y + 0.5f) + rest;
  if (k.p.y < g) { k.p.y = g; if (k.v.y < 0) k.v.y *= -0.35f; float f = std::max(0.f, 1 - 5 * dt); k.v.x *= f; k.v.z *= f; k.w *= std::max(0.f, 1 - 4.5f * dt); f3 want = up.y > 0.8f ? V3(0, 1, 0) : norm(V3(up.x, 0, up.z)); k.w += simd_cross(up, want) * 60 * dt;
    if (simd_length(k.v) < 0.08f && simd_length(k.w) < 0.15f) { k.awake = false; k.v = k.w = V3(0, 0, 0); } }
}
void World::aiDrive(int me, float dt) { cars[size_t(me)].computer = true;
  Car& c = cars[me]; c.in.wheel = false; c.in.pull = c.in.clutch = 0; /* what the player's hands and feet did last does not count any more */ const bool street = track->kind == MAIN; const float mu = c.spec.grip * (street ? .66f : .84f) * c.aiSkill, slow = (street ? 5.f : 6.6f) * c.aiSkill; auto h = track->nearest(c.p.x, c.p.z, c.hint); c.hint = h.i; /* a ramp's loop passes close to its own start: stay on this leg */ float v = std::max(c.speed(), 0.f), vmax = 95, look = 7 + v * 0.42f;
  for (float d = 0; d < 170; d += 6) { auto q = track->sample(h.s + d); float k = fabsf(q.i >= 0 ? track->at(q.i).k : 0); float vc = sqrtf(mu * G * (1 + v * v * 0.00007f) / std::max(k, 0.0006f)); vmax = std::min(vmax, sqrtf(vc * vc + 2 * slow * std::max(0.f, d - v * 0.12f))); }
  // racing line: drift to the inside of the bend that is coming, outside before it
  auto kAt = [&](float d) { return track->at(track->sample(h.s + d).i).k; };
  float inside = clampf((kAt(v * 0.3f + 5) + kAt(v * 0.6f + 10)) * 130, -1, 1) * (h.hw - 2.6f), line = inside * 0.75f + c.aiOffset;
  for (int i = 0; i < int(cars.size()); i++) if (i != me && !cars[i].parked && !cars[i].gone()) { f3 d = cars[i].p - c.p; float a = simd_dot(d, h.t), l = simd_dot(d, h.r); if (a > 0 && a < 8 + v * 0.5f && fabsf(l) < 2.6f && fabsf(d.y) < 3) { float gap = c.speed() - cars[i].speed(); if (gap > -2) { line = h.d + (l > 0 ? -3.2f : 3.2f) * (1 - a / (9 + v * 0.5f)) + (line - h.d) * 0.3f; if (a < 7 && fabsf(l) < 1.6f) vmax = std::min(vmax, cars[i].speed() + 0.5f); } } }
  for (int i = 0; i < int(cars.size()); i++) if (i != me && !cars[i].parked && !cars[i].gone()) { f3 d = cars[i].p - c.p; float a = simd_dot(d, h.t), l = simd_dot(d, h.r); if (a > -6 && a < 6 && fabsf(l) < 5 && fabsf(l) > 1.2f && fabsf(d.y) < 3) { if (a < 1) vmax *= .97f; line = l > 0 ? std::min(line, h.d + std::max(l - 2.5f, -.7f)) : std::max(line, h.d + std::min(l + 2.5f, .7f)); } } // leave room for a car alongside
  const float room = std::max(.3f, h.hw - (h.walk > 0 && track->kind == MAIN ? 3.7f : 1.5f)); line = clampf(line, -room, room); if (const float k = kAt(0), wide = -h.d * copysignf(1, k) - room + .8f; fabsf(k) > .0015f && wide > 0) { vmax = std::min(vmax, std::max(v + .4f - wide, 9.f)); line = clampf(line + copysignf(wide, k), -room, room); } /* pushed wide in a bend: ease off and come back in */ auto t = track->sample(h.s + look); f3 goal = t.p + t.r * line, d = goal - c.p; float ang = atan2f(simd_dot(d, c.right()), simd_dot(d, c.fwd()));
  float wheel = atanf(2 * 2.65f * sinf(ang) / std::max(4.f, simd_length(d))) * (1 + v * v * 0.0006f); c.in.steer = clampf((wheel - c.axleAngle * .92f) / c.slipRange, -1, 1);
  float e = vmax - v; const float side = std::min(1.f, v * v * std::max(fabsf(kAt(0)), fabsf(kAt(4))) / (c.spec.grip * G)); c.in.throttle = clampf(e * 0.6f + 0.25f, 0, 1) * std::max(.2f, sqrtf(1 - side * side)); // what grip the bend leaves
  c.in.brake = clampf(-e * 0.28f - 0.15f, 0, 1); c.in.handbrake = c.in.nitro = false;
  if (v < 1.5f || fabsf(h.d) > h.hw + 6 || c.up().y < .3f) c.stuck += dt; else c.stuck = 0;
  if (c.stuck > 3) { auto q = track->sample(h.s + 4); c.place(q.p + q.r * c.aiOffset, q.t); }
}
static float laneOf(const Track& t, float hw, uint32_t seed) { switch (t.kind) { case AUTOBAHN: return hw / 1.525f * (seed & 1 ? 0.f : -1.f); case HIGHWAY: return hw * (seed & 1 ? .46f : -.46f); case RAMP: return t.oneway ? 0 : -hw * .47f; case RING: return 0; default: return -hw * .48f; } } // Japan drives on the left
World::Turn World::turnAt(const Car& c, int e) const { // where a car goes at the end of its road: onto the one it joins, or round and back. The seed decides, so it is known before the car gets there and can be signalled
  const Track& t = net->r[size_t(c.lane)]; const RoadEnd& E = t.end[e]; const uint32_t pick = (c.laneSeed * 1664525u + 1013904223u) >> 9; const f3 p = t.sample(e ? t.length : 0).p, f = t.sample(e ? t.length - .1f : 0).t * float(c.laneDir); Turn T{c.lane, -c.laneDir, clampf((e ? t.length : 0) - float(c.laneDir) * 9, 1, t.length - 1), 2, false};
  if (E.host >= 0 && net->r[size_t(E.host)].drivable()) { const Track& H = net->r[size_t(E.host)]; T.to = E.host; auto h = H.nearest(p.x, p.z); const float along = simd_dot(h.t, f); T.dir = H.oneway || along > .6f ? 1 : along < -.6f ? -1 : pick & 1 ? 1 : -1; if (!H.closed && h.s < 14) T.dir = 1; else if (!H.closed && !H.oneway && h.s > H.length - 14) T.dir = -1;
    const float go = E.type == RoadEnd::MERGE ? std::max(16.f, std::max(c.laneNow, 4.f) * 1.4f) : H.a[0].hw + 5; T.s = h.s + float(T.dir) * go; if (H.closed) T.s = fmodf(T.s + H.length, H.length); else T.s = clampf(T.s, 1, H.length - 1);
    const auto q = H.sample(T.s); const f3 r = norm(simd_cross(f, V3(0, 1, 0))), out = q.t * float(T.dir); const float bend = simd_dot(out, r); T.side = E.type == RoadEnd::MERGE ? (h.d > 0 ? 1 : 2) : fabsf(bend) < .38f && simd_dot(out, f) > 0 ? 0 : bend > 0 ? 2 : 1; }
  else if (t.oneway) T.lost = true;
  return T; }
// What stands in the way (parked cars and wrecks) between `from` and `to` metres ahead of position s: returns how far to the right the car has to keep to get past, 0 if its lane is free. `stop`: distance to the first thing it cannot pass, `near`: to the first one still ahead of it where it drives now.
float World::clearOf(const Car& c, const Track& t, float s, float dir, float d, float from, float to, float* stop, float* near) const {
  struct Block { float lo, hi, stop; }; Block B[96]; int n = 0; bool wreck = false; const float hx = c.spec.half.x, hz = c.spec.half.z; float room = 0; *stop = 1e9f; // where across the road the car's middle cannot be, nearest thing first
  auto look = [&](const Track::Hit& h, float a, f2 o, f2 ax, f2 half) { const f2 q = o - V2(h.p.x, h.p.z), al = simd_normalize(V2(h.t.x, h.t.z)) * dir, rt = V2(-al.y, al.x), az = V2(-ax.y, ax.x); const float along = simd_dot(q, al), lat = simd_dot(q, rt), ex = fabsf(simd_dot(ax, rt)) * half.x + fabsf(simd_dot(az, rt)) * half.y, ea = fabsf(simd_dot(ax, al)) * half.x + fabsf(simd_dot(az, al)) * half.y;
    const float lo = lat - ex - hx - .30f, hi = lat + ex + hx + .30f; room = h.hw - hx - .15f; if (fabsf(along) > ea + 1.6f || ((lo > room || hi < -room) && (d <= lo || d >= hi)) || n >= 96) return false; B[n++] = {lo, hi, a - ea - hz - 1.2f}; return true; };
  for (float a = from; a <= to; a += 3) { float at = s + a * dir; if (t.closed) at = fmodf(at + 2 * t.length, t.length); else if (at < 0 || at > t.length) continue; const auto h = t.sample(at); const float y = h.p.y;
    const f3 l = h.p + norm(simd_cross(h.t * dir, V3(0, 1, 0))) * d; auto see = [&](const Collider& o) { if (o.stuff != ARM && o.y1 > y + .35f && o.y0 < y + 1.4f) look(h, a, o.c, o.ax, o.h); }; // for barriers of level crossings it waits, see `gates`
    nearby(l.x, l.z, see); if (cellOf(l.x, l.z) != cellOf(h.p.x, h.p.z)) nearby(h.p.x, h.p.z, see); // a cell knows what lies up to 3 m outside it: too little from the middle of a wide road
    for (auto& o : cars) if (o.parked && o.lane < 0 && !o.gone() && &o != &c && fabsf(o.p.y - y) < 2 && simd_distance(o.p, h.p) < 9) { const f3 r = o.right(); wreck |= look(h, a, V2(o.p.x, o.p.z), simd_normalize(V2(r.x, r.z)), V2(o.spec.half.x, o.spec.half.z)); } }
  if (near) { *near = 1e9f; for (int k = 0; k < n; k++) if (d + c.laneOff > B[k].lo && d + c.laneOff < B[k].hi && B[k].stop > 0) *near = std::min(*near, B[k].stop); }
  float go = d;
  if (!wreck) { for (int k = 0; k < n; k++) if (d > B[k].lo && d < B[k].hi) { const float right = B[k].hi + .15f, left = B[k].lo - .15f; const bool R = right < room, L = left > -room; const float x = R && (!L || right + left < 2 * d) ? right : left; if (!R && !L) *stop = std::min(*stop, B[k].stop); else if (fabsf(x - d) > fabsf(go - d)) go = x; } return go - d; } // the town is laid out so that this is enough
  for (int k = 0; k < n; k++) if (go > B[k].lo && go < B[k].hi) { // a wreck can lie anywhere: the nearest place that is clear of everything so far, or stop
    float best = 1e9f; for (int q = -1; q <= 2 * k + 1; q++) { const float x = q < 0 ? d : q & 1 ? B[q / 2].hi + .15f : B[q / 2].lo - .15f; if ((q >= 0 && fabsf(x) > room) || fabsf(x - d) >= fabsf(best - d)) continue; bool free = true; for (int m = 0; m <= k && free; m++) free = x <= B[m].lo || x >= B[m].hi; if (free) best = x; }
    if (best > 1e8f) { *stop = B[k].stop; break; } go = best; }
  return go - d; }
void World::leave(Car& c, int e) { // at the end of a road
  const Turn T = turnAt(c, e); c.laneSeed = c.laneSeed * 1664525u + 1013904223u; const uint32_t pick = c.laneSeed >> 9; if (T.lost) { c.laneLost = true; c.laneNow = 0; return; }
  c.turnP[0] = c.p - V3(0, Car::COM + .01f, 0); c.turnD[0] = c.fwd(); c.lane = T.to; c.laneDir = T.dir; c.laneS = T.s; const Track& H = net->r[size_t(T.to)]; auto h = H.sample(T.s); c.laneD = laneOf(H, h.hw, pick >> 1); float stop; c.laneOff = c.laneShift = clearOf(c, H, T.s, float(T.dir), c.laneD, -c.spec.half.z, c.spec.half.z + 5, &stop); c.laneSide = 0; c.turnP[1] = h.p + h.r * (float(T.dir) * (c.laneD + c.laneOff)); c.turnD[1] = norm(h.t) * float(T.dir); c.turnL = std::max(simd_distance(c.turnP[0], c.turnP[1]) * 1.1f, 2.f); c.turnU = 0; c.laneV = c.laneTop * (H.fast() ? 1.9f : H.kind == MAIN ? 1.15f : H.kind == RAMP ? 1.2f : .85f); }
static f3 turnPoint(const Car& c, float u) { const float L = c.turnL; return c.turnP[0] * (2 * u * u * u - 3 * u * u + 1) + c.turnD[0] * L * (u * u * u - 2 * u * u + u) + c.turnP[1] * (3 * u * u - 2 * u * u * u) + c.turnD[1] * L * (u * u * u - u * u); } // on its way from one road to the next
void World::drive(Car& c, float dt) { // traffic keeps its lane and its distance; it is moved along the road rather than simulated
  if (c.laneLost) { c.v = c.laneVel = c.w = V3(0, 0, 0); return; }
  const Track& t = net->r[size_t(c.lane)]; const bool turning = c.turnU < 1; float dir = float(c.laneDir), left = t.closed ? 1e9f : c.laneDir > 0 ? t.length - c.laneS : c.laneS; const int e = c.laneDir > 0;
  if (--c.look <= 0) { c.look = 24; c.laneWant = turning ? std::min(c.laneV, 8.5f) : c.laneV; f3 f = c.fwd(), r = c.right(); for (auto& o : cars) { f3 d = o.p - c.p; float a = simd_dot(d, f); if (o.gone() || (o.parked && o.lane < 0 && (turning || a < left + 1.5f))) continue; /* wrecks on its own road: clearOf */ if (a <= .5f || a > 12 + c.laneNow * 1.7f || fabsf(simd_dot(d, r)) > 2.1f || fabsf(d.y) > 3) continue; float gap = a - 7; c.laneWant = std::min(c.laneWant, std::max(0.f, simd_dot(o.v, f)) + std::max(-4.f, gap * .35f)); }
    auto stopIn = [&](float d) { if (d > -1.5f && d < 70) c.laneWant = std::min(c.laneWant, d < 2.5f ? 0.f : sqrtf(2 * 3.2f * (d - 2))); };
    int sign = 0; if (turning) { sign = c.signal; // a wreck in the bend, or just behind it
      for (auto& o : cars) if (o.parked && o.lane < 0 && !o.gone() && &o != &c && simd_distance(o.p, c.p) < 30 && fabsf(o.p.y - c.p.y) < 3) { const f3 ox = o.right(), oz = o.fwd(); f3 was = c.p; float gone = 0; for (int k = 1; k <= 20; k++) { const float u = c.turnU + (1 - c.turnU) * std::min(k, 12) / 12.f; const f3 p = turnPoint(c, u) + c.turnD[1] * (std::max(k - 12, 0) * 1.f); gone += simd_distance(V2(p.x, p.z), V2(was.x, was.z)); was = p; const f3 q = o.p - p; if (fabsf(simd_dot(q, ox)) < o.spec.half.x + c.spec.half.x + .2f && fabsf(simd_dot(q, oz)) < o.spec.half.z + c.spec.half.x + .2f) { stopIn(std::max(gone - c.spec.half.z, 0.f)); break; } } } } else {
      float stop, near; c.laneShift = clearOf(c, t, c.laneS, dir, c.laneD, -c.spec.half.z - 1, 9 + c.laneNow * 1.9f, &stop, &near); if (near < 60) c.laneWant = std::min(c.laneWant, std::max(2.f, near / (fabsf(c.laneShift - c.laneOff) / 1.3f + .8f))); // slow enough to be across in time
      if (stop < 60) stopIn(stop); if (fabsf(c.laneShift) > .3f && c.laneD + c.laneShift > -c.spec.half.x - .35f && fabsf(c.laneOff) < .35f && !t.oneway) { // it takes some of the other lane: whoever comes the other way goes first
        bool wait = false; for (auto& o : cars) { if (&o == &c || (o.parked && o.lane < 0) || o.gone()) continue; const f3 d = o.p - c.p; const float a = simd_dot(d, f), l = simd_dot(d, r); wait |= a > 0 && a < 30 + 3 * simd_length(o.v) && l > -1 && l < 6 && fabsf(d.y) < 3 && simd_dot(o.v, f) < -1; }
        if (wait && c.waited < 9) { float free = 0; while (free < 40) { float st; if (clearOf(c, t, c.laneS, dir, c.laneD, free, free + 3, &st) != 0) break; free += 3; } c.laneShift = 0; stopIn(std::max(free - c.spec.half.z - 3, 0.f)); /* also when it has already begun to pull out */ c.waited += 24 * dt; } } else c.waited = 0;
      if (c.laneShift - c.laneOff > .45f) sign = 2; else if (c.laneShift - c.laneOff < -.45f) sign = 1;
      if (left < 14 + c.laneNow * 3.2f) if (const Turn T = turnAt(c, e); !T.lost && T.side) sign = T.side; }
    if (sign) { c.signal = sign; c.signalT = 1.3f; } else if ((c.signalT -= 24 * dt) <= 0) c.signal = 0;
    if (!turning) { float bend = 0; for (float a = 4; a < 44; a += 8) bend = std::max(bend, fabsf(t.at(t.sample(t.closed ? c.laneS + a * dir : clampf(c.laneS + a * dir, 0, t.length - .1f)).i).k)); c.laneWant = std::min(c.laneWant, sqrtf(2.6f / std::max(bend, 1e-4f))); if (left < 60 && t.end[e].type != RoadEnd::MERGE) c.laneWant = std::min(c.laneWant, sqrtf(6.5f * 6.5f + 5 * std::max(0.f, left - 6)));
      if (size_t(c.lane) < haltsOf.size()) for (int k : haltsOf[size_t(c.lane)]) { const Halt& q = halts[size_t(k)]; if (q.dir != c.laneDir) continue; float d = (q.s - c.laneS) * dir - c.spec.half.z; int L = lightAt(q.phase, q.side, now); if (L == 0 || (L == 1 && d > c.laneNow * 1.6f)) stopIn(d); }
      for (auto& g : gates) if (g.closed && simd_dot(g.in, f) > .5f) { f3 d = g.p - c.p; float a = simd_dot(d, g.in) - c.spec.half.z; if (a > 0 && fabsf(simd_dot(d, r)) < 9 && fabsf(d.y) < 4) stopIn(a); } } // whoever is past the barrier drives on
    c.laneWant = std::max(0.f, c.laneWant); }
  c.laneNow += clampf(c.laneWant - c.laneNow, -7 * dt, 2.2f * dt); f3 at, fw;
  if (c.turnU >= 1) { const float quick = std::min(1.5f, .40f * c.laneNow), v = clampf((c.laneShift - c.laneOff) * 1.6f, -quick, quick); c.laneSide += clampf(v - c.laneSide, -2.4f * dt, 2.4f * dt); c.laneSide = clampf(c.laneSide, -quick, quick); c.laneOff += c.laneSide * dt; }
  if (turning) { c.turnU = std::min(1.f, c.turnU + c.laneNow * dt / c.turnL); float u = c.turnU, L = c.turnL; f3 a = c.turnP[0], b = c.turnP[1], da = c.turnD[0] * L, db = c.turnD[1] * L; at = turnPoint(c, u); fw = norm(a * (6 * u * u - 6 * u) + da * (3 * u * u - 4 * u + 1) + b * (6 * u - 6 * u * u) + db * (3 * u * u - 2 * u)); }
  else { c.laneS += c.laneNow * dt * dir; if (t.closed) c.laneS = fmodf(c.laneS + t.length, t.length); else if ((c.laneDir > 0 ? t.length - c.laneS : c.laneS) < c.spec.half.z + .5f) { leave(c, e); return; } auto h = t.sample(c.laneS); at = h.p + h.r * (dir * (c.laneD + c.laneOff)); fw = norm(norm(h.t) * dir + h.r * (dir * c.laneSide / std::max(c.laneNow, 2.f))); }
  f3 rt = norm(simd_cross(fw, V3(0, 1, 0))); c.p = at + V3(0, Car::COM + .01f, 0); c.q = simd_quaternion(simd_matrix(rt, norm(simd_cross(rt, fw)), -fw)); c.v = c.laneVel = fw * c.laneNow; c.w = V3(0, 0, 0); }
void World::spawn(Car& c, int road, float s, uint32_t seed) { const Track& t = net->r[size_t(road)]; c.lane = c.home = road; c.laneSeed = seed; c.laneDir = t.oneway || (seed >> 5 & 1) ? 1 : -1; c.laneS = s; c.laneD = laneOf(t, t.sample(s).hw, seed >> 7); c.turnU = 1; c.laneSide = c.waited = c.signalT = 0; c.signal = 0; { float stop; c.laneOff = c.laneShift = clearOf(c, t, s, float(c.laneDir), c.laneD, -c.spec.half.z, c.spec.half.z + 4, &stop); } c.laneLost = false; c.laneV = c.laneTop * (t.fast() ? 1.9f : t.kind == MAIN ? 1.15f : .85f); c.laneNow = c.laneWant = c.laneV * .8f; c.look = 0; drive(c, 0); }
void World::draught(Car& c) { // the hole that a car ahead leaves in the air, up to some 35 m behind it. A lorry's is bigger
  c.towWant = 0; const float sp = simd_length(c.v); if (sp < 14) return; const f3 dir = c.v / sp;
  for (auto& o : cars) { if (&o == &c || (o.parked && o.lane < 0) || o.gone()) continue; f3 d = o.p - c.p; const float along = simd_dot(d, dir), a = along - o.spec.half.z - c.spec.half.z; if (a < -.5f || a > 35) continue; const float v = simd_dot(o.v, dir), wide = std::max(o.spec.half.x, .8f); if (v < 11) continue; const float off = simd_length(d - dir * along), size = clampf(o.spec.half.x * o.spec.half.y / .57f, .8f, 1.35f);
    const float w = std::min(1.f, (1 - smooth01(5, 35, a)) * (1 - smooth01(wide * .7f, wide * 1.5f + a * .03f, off)) * size * std::min(1.f, v / sp)); if (w > c.towWant) { c.towWant = w; c.towBy = int(&o - cars.data()); } } }
void World::step(float dt) {
  for (auto& c : cars) if (c.remote) { if (c.p.y < -300) continue; c.aimP += c.aimV * dt; c.v += (c.aimV - c.v) * std::min(1.f, 9 * dt); c.p += c.v * dt + (c.aimP - c.p) * std::min(1.f, 7 * dt); c.aimQ = simd_normalize(simd_mul(simd_quaternion(c.aimTurn * dt, V3(0, 1, 0)), c.aimQ)); c.q = simd_slerp(c.q, c.aimQ, std::min(1.f, 10 * dt)); for (auto& w : c.wh) w.angle += w.omega * dt; } // a blow moves it at once, until its own computer has said what became of it
    else if (!c.parked) { if (--c.towLook <= 0) { c.towLook = 16; draught(c); } c.tow += (c.towWant - c.tow) * std::min(1.f, 3 * dt); stepCar(c, dt); collideStatic(c); }
    else if (c.lane >= 0) drive(c, dt);
    else if (float sp = simd_length(V2(c.v.x, c.v.z)); sp > .04f || fabsf(c.w.y) > .04f) { // a parked car that was hit slides on locked wheels until friction stops it
      c.v *= std::max(0.f, 1 - 6.5f * dt / std::max(sp, .01f)); c.v.y = 0; float w = c.w.y; w -= copysignf(std::min(fabsf(w), 5 * dt), w); c.w = V3(0, w, 0); c.p += c.v * dt; c.q = simd_normalize(simd_mul(simd_quaternion(w * dt, V3(0, 1, 0)), c.q)); collideStatic(c); if (net) c.p.y = net->ground(c.p.x, c.p.z, c.p.y) + Car::COM + .01f; }
  for (size_t i = 0; i < cars.size(); i++) if (!cars[i].gone()) for (size_t j = i + 1; j < cars.size(); j++) if (!(cars[i].driven() && cars[j].driven()) && !(cars[i].remote && cars[j].remote) && !cars[j].gone()) collideCars(cars[i], cars[j]);
  for (auto& c : cars) if (c.lane >= 0 && simd_distance(c.v, c.laneVel) > .8f) c.lane = -1;
  for (auto& k : cones) stepCone(k, dt);
}
void World::advance(float dt) { clock += dt; if (!pieces.empty()) stepPieces(std::min(dt, .05f)); acc += std::min(dt, 0.1f); while (acc >= stepT) { step(stepT); acc -= stepT; } }
float World::waterAt(f3 p) const { return p.y < WATER_Y + 1 ? WATER_Y : !net->ter.zone.empty() && net->ter.biome(p.x, p.z) == B_LAKE && net->ter.at(p.x, p.z) < LAKE_Y ? LAKE_Y : -99; }
float World::cameraClip(f3 a, f3 b) const {
  float best = 1; for (int s = 1; s <= 10; s++) { float t = s / 10.f; f3 p = a + (b - a) * t; bool hit = false; nearby(p.x, p.z, [&](const Collider& o) { if (o.stuff == WOODY || p.y > o.y1 || p.y < o.y0) return; f2 d = V2(p.x, p.z) - o.c; if (fabsf(simd_dot(d, o.ax)) < o.h.x + 0.35f && fabsf(simd_dot(d, V2(-o.ax.y, o.ax.x))) < o.h.y + 0.35f) hit = true; }); nearRails(p.x, p.z, [&](const Rail& o) { if (o.height < 1.6f) return; f2 e = o.b - o.a, q = V2(p.x, p.z) - o.a; float L2 = simd_dot(e, e), t = simd_dot(q, e) / L2; if (t < 0 || t > 1 || p.y > lerpf(o.ya, o.yb, t) + o.height || p.y < o.ya - 1) return; f2 m = V2(-e.y, e.x) / sqrtf(L2); if (simd_dot(q, m) * simd_dot(V2(a.x, a.z) - o.a, m) < 0 || fabsf(simd_dot(q, m)) < .3f) hit = true; }); if (hit) { best = (s - 1) / 10.f; break; } } return best;
}
