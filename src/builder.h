// Building blocks shared by the city and the countryside: lights, signs, facades, lamps and road furniture.
#pragma once
#include "scene.h"
struct Builder {
  struct Lot { f2 c, ax, h; }; Scene& S; Mesh& M; Mesh& D; Rng R; std::vector<Lot> lots;
  Builder(Scene& s, uint64_t seed) : S(s), M(s.mesh), D(s.decals), R(seed) {}
  void light(f3 p, f3 c, float radius, float size, float cosOuter = -2, f3 dir = V3(0, -1, 0)) { S.lights.push_back({{p.x, p.y, p.z}, radius, {c.x, c.y, c.z}, cosOuter, {dir.x, dir.y, dir.z}, size}); }
  void collider(f3 c, f3 axX, float hx, float hz, float y0, float y1, float b = 0.2f) { f2 a = simd_normalize(V2(axX.x, axX.z)); S.world.cols.push_back({V2(c.x, c.z), a, V2(hx, hz), y0, y1, b}); }
  // sign quad facing +z of t, centred at (x,y,z)
  void sign(Mesh& m, const Xf& t, f3 c, float w, float h, int kind, int idx, int glow, uint32_t mat = M_SIGN) {
    f4 r = atlasRect(kind, idx); m.set(mat, uint32_t(glow));
    m.quad(t.pt(c.x - w / 2, c.y - h / 2, c.z), t.pt(c.x + w / 2, c.y - h / 2, c.z), t.pt(c.x + w / 2, c.y + h / 2, c.z), t.pt(c.x - w / 2, c.y + h / 2, c.z), V2(r.x, r.w), V2(r.z, r.w), V2(r.z, r.y), V2(r.x, r.y));
  }
  void signDouble(const Xf& t, f3 c, float w, float h, float d, int kind, int idx, int glow) { // boxed light sign, faces along +-x of t
    M.set(M_METAL, 0, rgba(.08, .08, .09)); M.box(t, c, V3(d / 2, h / 2 + .05f, w / 2 + .05f));
    Xf a = t; a.o = t.pt(c.x, c.y, c.z); a.z = t.x; a.x = -t.z; sign(M, a, V3(0, 0, d / 2 + .02f), w, h, kind, idx, glow); a.z = -t.x; a.x = t.z; sign(M, a, V3(0, 0, d / 2 + .02f), w, h, kind, idx, glow);
  }
  void wall(const Xf& t, float x0, float x1, float y0, float y1, float z, uint32_t mat, uint32_t param, uint32_t col) { // facade facing +z, uv = metres from left edge / ground
    M.set(mat, param, col); M.quad(t.pt(x0, y0, z), t.pt(x1, y0, z), t.pt(x1, y1, z), t.pt(x0, y1, z), V2(0, y0), V2(x1 - x0, y0), V2(x1 - x0, y1), V2(0, y1));
  }
  void block(const Xf& t, float w, float d, float y0, float y1, uint32_t mat, uint32_t param, uint32_t col, uint32_t front = ~0u) { // t.z faces the street, front at z=0
    wall(t, -w / 2, w / 2, y0, y1, 0, front == ~0u ? mat : front, param, col);
    Xf b = t; b.o = t.pt(0, 0, -d); b.x = -t.x; b.z = -t.z; wall(b, -w / 2, w / 2, y0, y1, 0, mat, param + 7, col);
    Xf l = t; l.o = t.pt(-w / 2, 0, -d / 2); l.z = -t.x; l.x = t.z; wall(l, -d / 2, d / 2, y0, y1, 0, mat, param + 3, col);
    Xf r = t; r.o = t.pt(w / 2, 0, -d / 2); r.z = t.x; r.x = -t.z; wall(r, -d / 2, d / 2, y0, y1, 0, mat, param + 5, col);
    M.set(M_ROOF, param); M.quad(t.pt(-w / 2, y1, 0), t.pt(w / 2, y1, 0), t.pt(w / 2, y1, -d), t.pt(-w / 2, y1, -d));
  }
  void roofStuff(const Xf& t, float w, float d, float y, bool hero) {
    M.set(M_CONCRETE, 0, rgba(.42, .41, .40)); float e = .16f, ph = .55f;
    M.box(t, V3(0, y + ph, -e), V3(w / 2, ph, e)); M.box(t, V3(0, y + ph, -d + e), V3(w / 2, ph, e)); M.box(t, V3(-w / 2 + e, y + ph, -d / 2), V3(e, ph, d / 2)); M.box(t, V3(w / 2 - e, y + ph, -d / 2), V3(e, ph, d / 2));
    M.curCls = 1; int n = R.i(2, 5); for (int k = 0; k < n; k++) { float bw = R.r(.6, 1.5), bh = R.r(.5, 1.1); f3 c = V3(R.r(-w / 2 + 2, w / 2 - 2), y + bh, R.r(-d + 2, -2)); M.set(M_METAL, 0, rgba(.55, .56, .55)); M.box(t, c, V3(bw, bh, .6f)); M.set(M_METAL, 0, rgba(.1, .1, .1)); M.cyl(t.pt(c.x, y + bh * 2, c.z), t.pt(c.x, y + bh * 2 + .06f, c.z), .42f, .42f, 12); }
    if (R.p(.5)) { f3 c = V3(R.r(-w / 4, w / 4), y, -d * .6f); M.set(M_METAL, 0, rgba(.6, .66, .66)); M.cyl(t.pt(c.x, y + 1.6f, c.z), t.pt(c.x, y + 4, c.z), 1.3f, 1.3f, 16); M.cyl(t.pt(c.x, y + 4, c.z), t.pt(c.x, y + 4.5f, c.z), 1.3f, .2f, 16); M.set(M_GALV); for (int q = 0; q < 4; q++) M.box(t, V3(c.x + (q & 1 ? .8f : -.8f), y + .8f, c.z + (q & 2 ? .8f : -.8f)), V3(.06f, .8f, .06f)); }
    M.curCls = 0;
    if (hero && y > 45) { M.set(M_GALV); M.cyl(t.pt(0, y, -d / 2), t.pt(0, y + 9, -d / 2), .12f, .05f, 6); M.set(M_EMISSIVE, 60, rgba(1, .05, .03)); M.sphere(t.pt(0, y + 9.1f, -d / 2), V3(.28f, .28f, .28f), 8); }
  }
  void building(const Xf& t, float w, float d, float h, uint32_t seed, int style, bool hero) {
    static const f3 tints[] = {V3(.62,.60,.56), V3(.45,.42,.40), V3(.70,.69,.68), V3(.50,.38,.31), V3(.36,.38,.42), V3(.60,.55,.47), V3(.28,.29,.31), V3(.55,.58,.60)};
    f3 tint = tints[R.i(0, 7)]; uint32_t col = rgba(tint), par = seed & 0xffff; float gh = 4.4f, fl = 3.5f; int floors = std::max(1, int((h - gh) / fl)); h = gh + floors * fl;
    uint32_t mat = style == 0 ? M_OFFICE : M_APARTMENT;
    block(t, w, d, gh, h, mat, par, col);
    wall(t, -w / 2, w / 2, 0, gh, 0, hero ? M_SHOP : mat, par, col); // ground floor
    { Xf b = t; b.o = t.pt(0, 0, -d); b.x = -t.x; b.z = -t.z; wall(b, -w / 2, w / 2, 0, gh, 0, M_CONCRETE, par, col); Xf l = t; l.o = t.pt(-w / 2, 0, -d / 2); l.z = -t.x; l.x = t.z; wall(l, -d / 2, d / 2, 0, gh, 0, M_CONCRETE, par, col); Xf r = t; r.o = t.pt(w / 2, 0, -d / 2); r.z = t.x; r.x = -t.z; wall(r, -d / 2, d / 2, 0, gh, 0, M_CONCRETE, par, col); }
    roofStuff(t, w, d, h, hero); f3 c = t.pt(0, 0, -d / 2); collider(c, t.x, w / 2, d / 2, -5, h); S.occluders.push_back({V2(c.x, c.z), S.world.cols.back().ax, V2(w / 2 - .15f, d / 2 - .15f), -1, h - .2f});
    if (!hero) return;
    M.set(M_CONCRETE, 0, rgba(tint * .8f)); M.box(t, V3(0, gh - .12f, .28f), V3(w / 2, .14f, .30f)); // canopy ledge over the shops
    M.curCls = 1;
    for (int s = -1; s <= 1; s += 2) M.box(t, V3(s * (w / 2 - .22f), gh / 2, .1f), V3(.22f, gh / 2, .12f));
    if (style == 0) { int n = std::max(2, int(w / 3)); M.set(M_METAL, 0, rgba(tint * .45f)); for (int k = 0; k <= n; k++) M.box(t, V3(-w / 2 + w * k / n, (gh + h) / 2, .11f), V3(.07f, (h - gh) / 2, .13f)); for (int f = 1; f <= floors; f++) M.box(t, V3(0, gh + f * fl, .08f), V3(w / 2, .09f, .10f)); }
    else { int bays = std::max(1, int(w / 4.2f)); float bw = w / bays; bool balc = style == 1;
      for (int f = 0; f < floors; f++) { float y = gh + f * fl; if (balc) {
          M.set(M_CONCRETE, 0, rgba(tint * .92f)); M.box(t, V3(0, y + .06f, .62f), V3(w / 2 - .15f, .09f, .62f));
          if ((seed >> 3) & 1) { M.box(t, V3(0, y + .62f, 1.20f), V3(w / 2 - .15f, .50f, .05f)); } else { M.set(M_GALV); M.box(t, V3(0, y + 1.12f, 1.2f), V3(w / 2 - .15f, .03f, .03f)); for (float x = -w / 2 + .2f; x < w / 2 - .15f; x += .32f) M.box(t, V3(x, y + .6f, 1.2f), V3(.012f, .5f, .012f), 4 | 8); }
          M.set(M_CONCRETE, 0, rgba(.75, .75, .73)); for (int b = 1; b < bays; b++) M.box(t, V3(-w / 2 + b * bw, y + 1.1f, .6f), V3(.03f, 1.0f, .55f)); }
        for (int b = 0; b < bays; b++) if (R.p(balc ? .55 : .35)) { float x = -w / 2 + (b + .28f) * bw, z = balc ? .32f : .24f, yy = balc ? y + .47f : y + .5f; M.set(M_METAL, 0, rgba(.72, .72, .69)); M.box(t, V3(x, yy, z), V3(.40f, .30f, .17f)); M.set(M_METAL, 0, rgba(.09, .09, .09)); M.cyl(t.pt(x - .08f, yy, z + .17f), t.pt(x - .08f, yy, z + .19f), .23f, .23f, 10); } }
      M.set(M_METAL, 0, rgba(.5, .5, .48)); float px = w / 2 - .5f; M.cyl(t.pt(px, .1f, .1f), t.pt(px, h, .1f), .06f, .06f, 6, false); }
    M.curCls = 0;
    // shop header, projecting signs, vending machines
    int hs = R.i(0, 15); float hw = std::min(w - 1.0f, 8.0f); if (R.p(.85)) { M.set(M_METAL, 0, rgba(.06, .06, .07)); M.box(t, V3(0, gh - .62f, .16f), V3(hw / 2 + .06f, hw / 8 * .62f + .05f, .1f)); sign(M, t, V3(0, gh - .62f, .29f), hw, hw / 4 * .62f, 1, hs, 34); light(t.pt(0, gh - .8f, 1.3f), atlasColor(1, hs) * 9, 11, .8f); }
    if (style != 0 || R.p(.45)) { int n = floors > 4 && R.p(.6) ? 2 : 1; for (int k = 0; k < n; k++) { int vi = R.i(0, 15); float sh = std::min(R.r(5, 9), h - gh - .5f), sw = sh / 4, x = (k ? -1 : 1) * (w / 2 - .5f), y = gh + .6f + sh / 2 + (R.p(.4) && h > 20 ? 4 : 0); if (y + sh / 2 > h) y = h - sh / 2;
        signDouble(t, V3(x, y, .35f + sw / 2 + (style == 1 ? .95f : 0)), sw, sh, .28f, 0, vi, 44); M.set(M_GALV); for (int q = -1; q <= 1; q += 2) M.box(t, V3(x, y + q * sh * .3f, .25f), V3(.03f, .03f, .3f)); light(t.pt(x, y - sh * .2f, .5f + sw / 2 + (style == 1 ? 1.f : 0)) , atlasColor(0, vi) * 26, 19, 1.4f); } }
    if (style == 2 && w > 9) for (int f = 0; f < std::min(floors, 5); f++) if (R.p(.6)) { int k = R.i(0, 15); sign(M, t, V3(R.r(-.1, .1) * w, gh + f * fl + .45f, .06f), std::min(w * .72f, 7.f), std::min(w * .72f, 7.f) / 4 * .55f, 1, k, 26); }
    if (R.p(.42)) { float x = (R.p(.5) ? 1 : -1) * (w / 2 - 1.4f); int n = R.i(1, 2); for (int k = 0; k < n; k++) { float xx = x - copysignf(k * 1.08f, x); M.set(M_METAL, 0, k ? rgba(.75, .05, .05) : rgba(.85, .86, .88)); M.box(t, V3(xx, .95f + Track::CURB, .48f), V3(.5f, .92f, .37f)); sign(M, t, V3(xx, .95f + Track::CURB, .865f), .96f, 1.78f, 4, k, 30); } light(t.pt(x, 1.3f, 1.4f), V3(.8, .92, 1) * 7, 8, .6f); collider(t.pt(x, 0, .48f), t.x, .6f + .5f * (n - 1), .4f, 0, 2); }
    if (h < 34 && h > 14 && w > 11 && R.p(.42)) { int b = R.i(0, 3); float bs = std::min(w * .8f, 10.f); M.curCls = 1; M.set(M_GALV); for (int k = -2; k <= 2; k++) { M.box(t, V3(k * bs / 4.4f, h + bs * .3f + .8f, -1.4f), V3(.07f, bs * .3f + .8f, .07f)); M.cyl(t.pt(k * bs / 4.4f, h + .3f, -4), t.pt(k * bs / 4.4f, h + bs * .5f, -1.4f), .05f, .05f, 5, false); } M.curCls = 0;
      M.set(M_METAL, 0, rgba(.05, .05, .05)); M.box(t, V3(0, h + 1.4f + bs * .3f, -1.25f), V3(bs / 2 + .15f, bs * .3f + .15f, .1f)); f4 r = atlasRect(2, b); M.set(M_SIGN, 30); float y0 = h + 1.4f, y1 = y0 + bs * .6f, cv = (r.y + r.w) / 2, dv = (r.w - r.y) * .3f; M.quad(t.pt(-bs / 2, y0, -1.13f), t.pt(bs / 2, y0, -1.13f), t.pt(bs / 2, y1, -1.13f), t.pt(-bs / 2, y1, -1.13f), V2(r.x, cv + dv), V2(r.z, cv + dv), V2(r.z, cv - dv), V2(r.x, cv - dv)); light(t.pt(0, y0 + bs * .2f, 2), atlasColor(2, b) * 60, 34, 4); }
  }
  void lamp(f3 base, f3 toRoad, float reach, float h, f3 col, float power) {
    Xf t = frameFrom(base, toRoad); M.curCls = 0; M.set(M_METAL, 0, rgba(.16, .17, .18)); M.cyl(t.pt(0, 0, 0), t.pt(0, h - .6f, 0), .10f, .065f, 10, false); M.cyl(t.pt(0, 0, 0), t.pt(0, .9f, 0), .15f, .13f, 10);
    M.tube({t.pt(0, h - .6f, 0), t.pt(0, h - .15f, reach * .15f), t.pt(0, h + .05f, reach * .45f), t.pt(0, h + .1f, reach)}, .05f, 8); M.box(t, V3(0, h + .1f, reach + .35f), V3(.17f, .07f, .5f)); M.set(M_EMISSIVE, 110, rgba(col)); M.box(t, V3(0, h + .02f, reach + .35f), V3(.13f, .015f, .42f)); light(t.pt(0, h - .05f, reach + .35f), col * power, 30, .3f, .10f, V3(0, -1, 0));
  }
  void trafficLight(const Xf& t, float reach, int phase) {
    M.set(M_METAL, 0, rgba(.3, .31, .32)); M.cyl(t.pt(0, 0, 0), t.pt(0, 6, 0), .09f, .08f, 10); M.cyl(t.pt(0, 5.7f, 0), t.pt(-reach, 5.9f, 0), .06f, .05f, 8); M.set(M_METAL, 0, rgba(.05, .05, .055)); M.box(t, V3(-reach + .3f, 5.75f, .1f), V3(.72f, .24f, .12f)); const f3 c[3] = {V3(.05, 1, .75), V3(1, .6, .05), V3(1, .06, .04)};
    for (int k = 0; k < 3; k++) { bool on = k == phase; M.set(M_EMISSIVE, on ? 90 : 1, rgba(on ? c[k] : c[k] * .3f)); f3 p = t.pt(-reach - .14f + k * .44f, 5.75f, .22f); M.cyl(p, p + t.z * .02f, .16f, .16f, 14); } light(t.pt(-reach + .3f, 5.6f, 1), c[phase] * 8, 12, .3f); collider(t.o, t.x, .12f, .12f, 0, 6);
  }
  void roadText(const Track& T, float s, float d, int misc, float w, float l) { auto h = T.sample(s); f3 x = h.r, z = h.t; f3 c = h.p + x * d + V3(0, .012f, 0); f4 r = atlasRect(4, misc); D.set(M_DECALSIGN, 0); D.quad(c - x * w / 2 - z * l / 2, c + x * w / 2 - z * l / 2, c + x * w / 2 + z * l / 2, c - x * w / 2 + z * l / 2, V2(r.x, r.w), V2(r.z, r.w), V2(r.z, r.y), V2(r.x, r.y)); }
  void gantry(const Track& T, float s, int kind, bool start) {
    auto h = T.sample(s); Xf t = frameFrom(h.p, -h.t); float w = h.hw + (h.elevated ? .3f : 1.2f), y = 6.4f; M.set(M_METAL, 0, start ? rgba(.09, .09, .1) : rgba(.55, .57, .58));
    for (int e = -1; e <= 1; e += 2) { M.box(t, V3(e * w, y / 2, 0), V3(.16f, y / 2, .16f)); if (!h.elevated) collider(t.pt(e * w, 0, 0), t.x, .2f, .2f, h.p.y - 1, h.p.y + 6); }
    for (float yy : {y, y + 1.1f}) for (float z : {-.35f, .35f}) M.box(t, V3(0, yy, z), V3(w + .1f, .05f, .05f)); int n = int(w * 2 / 1.1f); for (int k = 0; k < n; k++) { float x0 = -w + k * 2 * w / n, x1 = x0 + 2 * w / n; for (float z : {-.35f, .35f}) M.cyl(t.pt(x0, k & 1 ? y : y + 1.1f, z), t.pt(x1, k & 1 ? y + 1.1f : y, z), .028f, .028f, 5, false); }
    if (start) { M.set(M_METAL, 0, rgba(.02, .02, .02)); M.box(t, V3(0, y + .5f, .5f), V3(6.2f, .8f, .08f)); sign(M, t, V3(0, y + .5f, .59f), 6.0f, 1.5f, 1, 12, 46); Xf b = t; b.z = -t.z; b.x = -t.x; sign(M, b, V3(0, y + .5f, -.41f), 6.0f, 1.5f, 1, 12, 46); light(t.pt(0, y - .4f, 1.6f), V3(1, .25, .2) * 26, 18, 2.4f); light(t.pt(0, y - .4f, -1.6f), V3(.8, .9, 1) * 40, 20, 2.4f); M.set(M_EMISSIVE, 90, rgba(.85, .93, 1)); for (int k = -3; k <= 3; k++) M.box(t, V3(k * 1.9f, y - .1f, 0), V3(.5f, .04f, .12f)); }
    else { for (int k = -1; k <= 1; k += 2) { float x = k * 3.2f; M.set(M_METAL, 0, rgba(.3, .3, .3)); M.box(t, V3(x, y + .75f, .48f), V3(2.75f, 1.4f, .05f)); sign(M, t, V3(x, y + .75f, .56f), 5.4f, 2.7f, 3, kind + (k > 0), 5); } light(t.pt(0, y - .6f, 2.2f), V3(.9, .95, 1) * 22, 12, 1.5f); }
  }
  void tree(f3 p, float h) { int id = S.put(S.prop("ginkgo0") + R.i(0, 2), p, R.r(0, 6.28f), h / 7.5f); collider(p, V3(1, 0, 0), .2f, .2f, -1, 4); breaks(id, WOODY, 5); }
  void breaks(int prop, uint8_t stuff, float strength) { auto& c = S.world.cols.back(); c.prop = prop; c.stuff = stuff; c.strength = strength; } // the last collider can be knocked down
  void trunk(int prop, f3 foot) { if (S.net.covers(foot.x, foot.z, foot.y, -1, .15f) >= 0) { S.hide(prop, true); return; } auto& q = S.placed[size_t(prop)]; S.world.cols.push_back(treeCollider(S.props[q.prop].name.c_str(), foot, q.i.scale, q.i.c, q.i.s)); S.world.cols.back().prop = prop; } // the trunk of a tree that stands there
  bool overlaps(f2 c, f2 ax, f2 h, float gapAlong) const {
    f2 az = V2(-ax.y, ax.x); for (auto& l : lots) { f2 d = c - l.c; float R2 = h.x + h.y + l.h.x + l.h.y; if (simd_dot(d, d) > R2 * R2) continue; f2 lz = V2(-l.ax.y, l.ax.x); bool sep = false;
      for (f2 a : {ax, az, l.ax, lz}) { float ra = fabsf(simd_dot(ax, a)) * h.x + fabsf(simd_dot(az, a)) * h.y, rb = fabsf(simd_dot(l.ax, a)) * l.h.x + fabsf(simd_dot(lz, a)) * l.h.y; if (fabsf(simd_dot(d, a)) > ra + rb + gapAlong) sep = true; } if (!sep) return true; }
    return false; }
};
