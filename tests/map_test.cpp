// The map file and what the game makes of it: joints, slopes, headroom, holes.
#include "../src/track.h"
#include <cstdio>
#include <chrono>
int main(int c, char** v) {
  auto t0 = std::chrono::steady_clock::now(); Net n; if (!n.load(c > 1 ? v[1] : "assets/map/map.bin")) return 1; float ms = std::chrono::duration<float>(std::chrono::steady_clock::now() - t0).count() * 1000; int bad = 0; size_t samples = 0, quads = 0; float km[8] = {};
  for (auto s : n.ter.step) if (s) quads += size_t(256 / (s * s));
  for (auto& t : n.r) { samples += t.a.size(); km[t.kind] += t.length / 1000; }
  printf("%zu roads, %zu samples, %zu land triangles, loaded in %.0f ms\nautobahn %.1f highway %.1f main %.1f small %.1f ramps %.1f rings %.1f rail %.1f km\n", n.r.size(), samples, quads * 2, ms, km[0], km[1], km[2], km[3], km[4], km[5], km[6]);
  auto fail = [&](const char* what, const Track& t, float s, float by) { auto h = t.sample(s); if (bad++ < 60) printf("  %s %.2f: %s (%.0f %.1f %.0f)\n", what, by, t.name.c_str(), h.p.x, h.p.y, h.p.z); };
  for (auto& t : n.r) { if (!t.drivable()) continue; float skip = -99;
    for (int e = 0; e < 2; e++) if (!t.closed && t.end[e].host >= 0) { auto h = n.r[size_t(t.end[e].host)].nearest(t.a[e ? t.a.size() - 1 : 0].p.x, t.a[e ? t.a.size() - 1 : 0].p.z); f3 p = e ? t.a.back().p : t.a.front().p; float gap = hypotf(h.p.x - p.x, h.p.z - p.z) - h.hw; if (gap > .6f && t.end[e].type != RoadEnd::BUTT && t.end[e].type != RoadEnd::LEAD) fail("end misses its road by", t, e ? t.length : 0, gap); const float lie = h.p.y + h.r.y * clampf(h.d, -h.hw, h.hw); if (gap < 1 && fabsf(lie - p.y) > .25f) fail("step at the end", t, e ? t.length : 0, lie - p.y); }
    for (float s = 1; s < t.length; s += 4) { auto h = t.sample(s); if (s - skip < 60) continue; float g = fabsf(h.t.y); if (g > (t.kind == SMALL ? .22f : t.kind == RAMP ? .22f : .17f)) { fail("too steep", t, s, g); skip = s; }
      for (float d : {-.8f, -.4f, 0.f, .4f, .8f}) { f3 p = h.p + h.r * (h.hw * d); float step = fabsf(n.ground(p.x, p.z, p.y + .5f) - p.y); if (step > .3f && !(fabsf(d) > .5f && !t.closed && std::min(s, t.length - s) < 12)) { fail("step in the road surface", t, s, step); skip = s; break; } } // another road's mouth sticking out of this one; the last metres of a widened mouth may overlap themselves
      if (!h.tunnel) for (float d : {-.8f, 0.f, .8f}) { f3 p = h.p + h.r * (h.hw * d); float y = n.ter.at(p.x, p.z); if (y > p.y + .06f) { fail("land above the road", t, s, y - p.y); skip = s; break; } if (!h.elevated && !t.bowl && y < p.y - 1.2f) { fail("road hangs in the air", t, s, p.y - y); skip = s; break; } }
      if (h.tunnel) { float y = n.ter.at(h.p.x, h.p.z); if (y < h.p.y + 6.5f && s > 16 && s < t.length - 16 && t.sample(s - 14).tunnel && t.sample(s + 14).tunnel) { fail("tunnel sticks out", t, s, h.p.y + 7 - y); skip = s; } } } }
  { size_t tried = 0, steps = 0; float worst = 0; for (auto& t : n.r) if (t.drivable()) for (float s = 14; s < t.length - 14; s += 5) { auto h = t.sample(s); if (h.tunnel || h.elevated) continue; for (int e = 0; e < 2; e++) { if (t.at(h.i).guard[e]) continue; float y = h.p.y; // a wheel that leaves the asphalt: nothing beside the road higher than a kerb
      for (float d = h.hw - .5f; d < h.hw + 6; d += .1f) { f3 p = h.p + h.r * (e ? d : -d); float g = n.ground(p.x, p.z, y + .34f); tried++; if (g - y > .2f) { steps++; worst = std::max(worst, g - y); } y = g; } } }
    printf("%zu places beside the roads, %zu steps up of more than 20 cm (worst %.2f m)\n", tried, steps, worst); if (steps > tried / 5000) { bad++; puts("  the roadsides are not smooth"); } }
  printf("%d problems\n", bad); return bad > 0; }
