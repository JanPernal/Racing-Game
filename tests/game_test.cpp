// Headless checks of route finding and the settings table. Exits non-zero on failure.
#include "../src/nav.h"
#include "../src/settings.h"
#include <cstdio>
static int fails = 0;
#define CHECK(c, ...) do { bool ok_ = (c); printf("%s  ", ok_ ? "PASS" : "FAIL"); printf(__VA_ARGS__); puts(""); fails += !ok_; } while (0)
int main(int, char** argv) {
  Net n; if (!n.load(NS_MAP)) return 1; std::vector<int> ok_; for (int i = 0; i < int(n.r.size()); i++) if (n.r[size_t(i)].drivable()) ok_.push_back(i); Nav nav; nav.build(n); Rng g(5); int bad = 0, trips = 0, ended = 0, turns = 0; float gap = 0, offRoad = 0;
  for (int k = 0; k < 160; k++) { auto& a = n.r[size_t(ok_[size_t(g.i(0, int(ok_.size()) - 1))])]; auto& b = n.r[size_t(ok_[size_t(g.i(0, int(ok_.size()) - 1))])]; f3 from = a.sample(g.f() * a.length * .99f).p, to = b.sample(g.f() * b.length * .99f).p; trips++; if (!nav.route(from, to)) { bad++; continue; } if (simd_distance(nav.path.back(), to) > 12) bad++;
    for (size_t i = 1; i < nav.path.size(); i++) gap = std::max(gap, simd_distance(nav.path[i], nav.path[i - 1])); for (auto& p : nav.path) { auto q = n.nearest(p.x, p.z, p.y); offRoad = std::max(offRoad, fabsf(q.h.d) - q.h.hw); } turns += int(nav.turns.size());
    // drive it: follow() must count the distance down and end at the goal
    for (size_t i = 1; i < nav.path.size() && nav.active; i++) { f3 p0 = nav.path[i - 1], p1 = nav.path[i]; for (int s = 1; s <= 4 && nav.active; s++) nav.follow(p0 + (p1 - p0) * (s / 4.f), p1 - p0); } if (nav.active && nav.path.size() > 1) printf("  trip %d from (%.0f %.0f) to (%.0f %.1f %.0f), %.0f m, %.0f m left\n", k, from.x, from.z, to.x, to.y, to.z, nav.along.back(), nav.left()); ended += nav.arrived || !nav.active || nav.path.size() < 2; }
  CHECK(bad == 0, "%d of %d random trips have no route", bad, trips); CHECK(gap < 30, "largest jump inside a route %.1f m", gap); CHECK(offRoad < 1.5f, "routes stay on the roads (worst %.1f m outside)", offRoad); CHECK(ended == trips, "%d of %d trips end at the destination", ended, trips); CHECK(turns > trips / 2, "%d directions given", turns);
  { auto& t = n.r[1]; nav.route(t.sample(200).p, t.sample(3000).p); nav.goalName = "X"; f3 far = n.r[2].sample(100).p; for (int i = 0; i < 60; i++) nav.follow(far, V3(1, 0, 0)); CHECK(nav.active && simd_distance(nav.path.front(), far) < 15 && nav.goalName == "X", "a driver who leaves the route gets a new one"); }
  Settings s; bool ok = true; for (int l = 0; l < 4; l++) { s.set(S_PRESET, l); ok &= s[S_PRESET] == l; } s.set(S_AO, 0); ok &= s[S_PRESET] == 4; s.set(S_PRESET, 2); CHECK(ok, "presets apply, and a single change makes the preset custom");
  for (int i = 0; i < SETTINGS; i++) for (int k = 0; k < 12; k++) { s.change(SettingId(i), k % 3 ? 1 : -1); int v = s[SettingId(i)]; ok &= v >= 0 && v < int(s.all[size_t(i)].options.size()); } CHECK(ok, "%d settings stay in range", int(SETTINGS));
  std::string f = std::string(argv[0]) + ".settings"; Settings r; ok = s.save(f) && r.load(f); for (int i = 0; i < SETTINGS; i++) ok &= r[SettingId(i)] == s[SettingId(i)]; if (FILE* o = fopen(f.c_str(), "w")) { fputs("shadows 99\nnonsense 3\nvsync -4\ngarbage", o); fclose(o); } r.load(f); ok &= r[S_SHADOW] == 3 && r[S_VSYNC] == 0; remove(f.c_str()); CHECK(ok, "settings survive saving, and a damaged file is harmless");
  printf("%d failure(s)\n", fails); return fails != 0; }
