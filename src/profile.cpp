#include "profile.h"
#include <cstdio>
#include <fstream>
#include <random>
#include <sstream>
#include <filesystem>
static bool plain(const std::string& s) { if (s.empty() || s.size() > 64) return false; for (char c : s) if (!isalnum(uint8_t(c)) && c != '_' && c != '-' && c != '.') return false; return true; }
static std::string num(double v) { char b[40]; snprintf(b, 40, "%.3f", v); std::string s = b; while (s.back() == '0') s.pop_back(); if (s.back() == '.') s.pop_back(); return s; }
Profile::Profile() { std::random_device r; char b[20]; snprintf(b, 20, "%08x%08x", unsigned(r()), unsigned(r())); device = b; }
bool Profile::parse(const std::string& all) {
  std::istringstream in(all); std::string l; if (!std::getline(in, l) || l.rfind("neon-shuto-profile ", 0) != 0) return false; sums.clear(); low.clear(); high.clear(); done.clear(); other.clear(); owner.clear(); for (auto& r : roads) r.second = Road{r.second.n, std::vector<bool>(size_t(r.second.n)), 0}; // the entries stay where they are: the chart points at them
  while (std::getline(in, l)) { if (!l.empty() && l.back() == '\r') l.pop_back(); std::istringstream w(l); std::string k, a, b; double v = 0; w >> k; bool ok = false;
    if (k == "device") { if (w >> a && plain(a)) { device = a; ok = true; } } else if (k == "owner") { if (w >> a && plain(a)) { owner = a; ok = true; } } else if (k == "sum") { if (w >> a >> b >> v && plain(a) && plain(b) && std::isfinite(v) && v >= 0) { sums[a][b] = std::max(sums[a][b], v); ok = true; } }
    else if (k == "low" || k == "high") { if (w >> a >> v && plain(a) && std::isfinite(v)) { (k == "low" ? low : high)[a] = v; ok = true; } } else if (k == "done") { if (w >> a && plain(a)) { done.insert(a); ok = true; } }
    else if (k == "road") { int n = 0; if (w >> n >> a && n > 0 && n < 4000 && a.size() == size_t(n + 3) / 4 && a.find_first_not_of("0123456789abcdef") == std::string::npos) { std::getline(w, b); if (b.size() > 1 && b.size() < 90) { Road q; q.n = n; q.on.resize(size_t(n)); for (int i = 0; i < n; i++) { const char c = a[size_t(i / 4)]; if ((c <= '9' ? c - '0' : c - 'a' + 10) >> (i % 4) & 1) { q.on[size_t(i)] = true; q.found++; } } Road& r = roads[b.substr(1)]; if (!r.n) r = q; else { Profile o; o.roads[b.substr(1)] = q; merge(o); } ok = true; } } }
    if (!ok && !l.empty()) other.push_back(l); }
  count(); version++; return true; }
std::string Profile::text() const {
  std::string s = "neon-shuto-profile " + std::to_string(FORMAT) + "\ndevice " + device + "\n"; if (!owner.empty()) s += "owner " + owner + "\n"; for (auto& k : sums) for (auto& d : k.second) s += "sum " + k.first + " " + d.first + " " + num(d.second) + "\n"; for (auto& k : low) s += "low " + k.first + " " + num(k.second) + "\n"; for (auto& k : high) s += "high " + k.first + " " + num(k.second) + "\n"; for (auto& k : done) s += "done " + k + "\n";
  for (auto& k : roads) { const Road& r = k.second; if (!r.found) continue; std::string h; for (int i = 0; i < r.n; i += 4) { int v = 0; for (int q = 0; q < 4 && i + q < r.n; q++) v |= int(r.on[size_t(i + q)]) << q; h += "0123456789abcdef"[v]; } s += "road " + std::to_string(r.n) + " " + h + " " + k.first + "\n"; } for (auto& l : other) s += l + "\n"; return s; }
bool Profile::load(const std::string& file) { for (const std::string& f : {file, file + ".old"}) { std::ifstream in(std::filesystem::path(f), std::ios::binary); if (!in) continue; std::stringstream s; s << in.rdbuf(); if (parse(s.str())) return true; } return false; }
bool Profile::save(const std::string& file) const { // first a new file, then the old one steps aside: whenever the power goes, one of them is whole
  namespace fs = std::filesystem; std::error_code e; const std::string t = file + ".new"; { std::ofstream out(fs::path(t), std::ios::binary | std::ios::trunc); out << text(); out.flush(); if (!out) return false; } fs::rename(file, file + ".old", e); e.clear(); fs::rename(t, file, e); return !e; }
void Profile::merge(const Profile& o) {
  for (auto& k : o.sums) for (auto& d : k.second) { double& v = sums[k.first][d.first]; v = std::max(v, d.second); } for (auto& k : o.low) if (auto i = low.find(k.first); i == low.end() || k.second < i->second) low[k.first] = k.second; for (auto& k : o.high) if (auto i = high.find(k.first); i == high.end() || k.second > i->second) high[k.first] = k.second; done.insert(o.done.begin(), o.done.end());
  for (auto& k : o.roads) { const Road& a = k.second; if (!a.n || !a.found) continue; Road& r = roads[k.first]; if (!r.n) { r.n = a.n; r.on.assign(size_t(a.n), false); } for (int i = 0; i < r.n; i++) if (!r.on[size_t(i)] && a.on[size_t(std::min(a.n - 1, int((float(i) + .5f) * float(a.n) / float(r.n))))]) { r.on[size_t(i)] = true; r.found++; } } // a road that has become longer or shorter in an update keeps its share
  for (auto& l : o.other) if (std::find(other.begin(), other.end(), l) == other.end()) other.push_back(l); count(); version++; }
double Profile::sum(const std::string& k) const { auto i = sums.find(k); double v = 0; if (i != sums.end()) for (auto& d : i->second) v += d.second; return v; }
void Profile::add(const std::string& k, double v) { if (v > 0) { sums[k][device] += v; version++; } }
double Profile::has(const std::string& k, double none) const { if (auto i = low.find(k); i != low.end()) return i->second; auto i = high.find(k); return i != high.end() ? i->second : none; }
bool Profile::best(const std::string& k, double v, bool lower) { auto& m = lower ? low : high; auto i = m.find(k); if (i != m.end() && (lower ? v >= i->second : v <= i->second)) return false; m[k] = v; version++; return true; }
void Profile::gain(int xp, const std::string& title, const std::string& line) { const int was = level(); add("xp", xp); if (!title.empty()) news.push_back({title, line, xp}); if (const int l = level(); l > was) news.push_back({"LEVEL " + std::to_string(l), "", 0}); if (news.size() > 12) news.erase(news.begin()); }
int Profile::level(double xp, double* into) { int l = 1; while (l < 9999 && xp >= needed(l)) xp -= needed(l++); if (into) *into = xp / needed(l); return l; }
// ---------------------------------------------------------------- the map
void Profile::chart(const Net& net) {
  known.assign(net.r.size(), Known{}); std::map<std::string, int> part; std::set<std::string> all; total = 0; byName.clear(); lastRoad = -1;
  for (size_t i = 0; i < net.r.size(); i++) { const Track& t = net.r[i]; Known& k = known[i]; if (!t.drivable()) continue; k.side = t.name == "Side Street"; k.name = t.name; k.key = t.name + " " + std::to_string(++part[t.name]); k.n = std::max(1, int(t.length / PIECE + .5f)); total += k.n; if (!k.side) all.insert(k.name);
    Road& r = roads[k.key]; if (r.n && r.n != k.n) { Road was = r; r = Road{k.n, std::vector<bool>(size_t(k.n)), 0}; if (was.found) { Profile o; o.roads[k.key] = was; merge(o); } } else if (!r.n) { r.n = k.n; r.on.assign(size_t(k.n), false); } k.r = &r; }
  namesAll = int(all.size()); count(); }
void Profile::count() { got = names = 0; byName.clear(); for (auto& k : known) if (k.r) { got += k.r->found; auto& q = byName[k.side ? k.key : k.name]; q.first += k.r->found; q.second += k.n; } for (auto& k : known) if (k.r && !k.side) if (auto& q = byName[k.name]; q.first > 0 && k.key == k.name + " 1") names++; }
bool Profile::knows(int road, float s) const { if (road < 0 || size_t(road) >= known.size() || !known[size_t(road)].r) return false; const Known& k = known[size_t(road)]; return k.r->on[size_t(std::clamp(int(s / PIECE), 0, k.n - 1))]; }
void Profile::drove(int road, float s) {
  if (road < 0 || size_t(road) >= known.size() || !known[size_t(road)].r) return; Known& k = known[size_t(road)]; const int i = std::clamp(int(s / PIECE), 0, k.n - 1); if (road == lastRoad && i == lastPiece) return; lastRoad = road; lastPiece = i; if (k.r->on[size_t(i)]) return;
  k.r->on[size_t(i)] = true; k.r->found++; got++; version++; auto& q = byName[k.side ? k.key : k.name]; const bool fresh = !q.first; q.first++; if (fresh && !k.side) names++;
  if (fresh) gain(k.side ? 20 : 100, k.side ? "" : "NEW ROAD", k.name); else add("xp", 2); if (q.first == q.second && !fresh) gain(k.side ? 10 : 150, k.side ? "" : "ROAD COMPLETE", k.name); }
// ---------------------------------------------------------------- achievements. online/lib/game.ts has the same list for the website; a test compares the two
const std::vector<Profile::Goal>& Profile::goals() { static const std::vector<Goal> G = {
  {"roads10", "GETTING AROUND", "Find 10 named roads", 200, "roads", 10}, {"roads50", "LOCAL DRIVER", "Find 50 named roads", 600, "roads", 50}, {"roadsall", "CARTOGRAPHER", "Find every named road", 2500, "roads", -1}, {"map25", "A QUARTER OF THE MAP", "Drive 25 % of all roads", 800, "map", 25}, {"map100", "NOTHING LEFT TO FIND", "Drive every road from end to end", 6000, "map", 99.5},
  {"km100", "WARMED UP", "Drive 100 km", 300, "km", 100}, {"km1000", "LONG HAUL", "Drive 1000 km", 2000, "km", 1000}, {"pass100", "THROUGH THE GAP", "Overtake 100 cars closely", 300, "passes", 100}, {"pass1000", "TRAFFIC SURGEON", "Overtake 1000 cars closely", 1500, "passes", 1000}, {"score50k", "NO HESITATION", "Bank 50,000 points in one run", 400, "score", 50000}, {"score250k", "FLOW", "Bank 250,000 points in one run", 1200, "score", 250000}, {"score1m", "UNTOUCHABLE", "Bank 1,000,000 points in one run", 4000, "score", 1000000},
  {"win1", "FIRST WIN", "Win a race", 300, "wins", 1}, {"win10", "REGULAR ON THE PODIUM", "Win 10 races", 1200, "wins", 10}, {"kmh300", "THREE HUNDRED", "Reach 300 km/h", 400, "top", 300}, {"crash1", "THAT WAS A WALL", "Have a crash nobody drives away from", 50, "crashes", 1}, {"online1", "NOT ALONE", "Drive online for the first time", 300, "online", 1}, {"onlinewin", "STREET KING", "Win a race against other players", 1000, "onlinewins", 1}}; return G; }
double Profile::reached(const Goal& g) const { const std::string w = g.what; return w == "roads" ? names : w == "map" ? double(found()) * 100 : w == "km" ? sum("metres") / 1000 : w == "score" || w == "top" ? has(w) : sum(w); }
void Profile::award() { for (auto& g : goals()) if (!done.count(g.key)) if (const double at = g.at < 0 ? std::max(1, namesAll) : g.at; reached(g) >= at) { done.insert(g.key); gain(g.xp, g.name, g.how); } }
// ---------------------------------------------------------------- overtaking
float Overtaking::worth(float g) { return g < .6f ? 3 : g < 1.3f ? 2 : g < 2.6f ? 1 : 0; }
Overtaking::End Overtaking::step(const World& w, float dt, bool hit) {
  const Car& me = w.cars[0]; const float v = simd_length(me.v); showT = std::max(0.f, showT - dt); if (seen.size() != w.cars.size()) seen.assign(w.cars.size(), {}); for (size_t i = 1; i < seen.size(); i++) { const bool on = w.cars[i].driven(); hit |= seen[i].driven && !on && simd_distance(w.cars[i].p, me.p) < 9; seen[i].driven = on; } if (hit && passes) { lost = true; return LOST; } // a car that was touched has left its lane
  if (me.ghost) forget(); // whoever cannot be hit takes no risk
  const f3 f = v > 3 ? me.v / v : me.fwd(), r = norm(simd_cross(f, V3(0, 1, 0)));
  for (size_t i = 1; i < w.cars.size(); i++) { const Car& c = w.cars[i]; Seen& s = seen[i]; s.rest = std::max(0.f, s.rest - dt); const f3 d = c.p - me.p; if (!c.driven() || fabsf(d.y) > 3 || simd_dot(d, d) > 3600) { s.ahead = false; continue; } const float a = simd_dot(d, f), side = fabsf(simd_dot(d, r)), closing = v - simd_dot(c.v, f);
    if (simd_distance(c.p, s.p) > 30) s.ahead = false; s.p = c.p; // it has just been put somewhere else
    if (s.ahead && a <= 0) { s.ahead = false; const float g = std::max(0.f, side - me.spec.half.x - c.spec.half.x), k = worth(g); if (k > 0 && v > SLOWEST && closing > 4 && s.rest <= 0) { s.rest = 5; passes++; const bool oncoming = simd_dot(c.v, f) < -2; if (k > 1) close++; const double p = 100 * k * std::min(3.f, v / 28) * (oncoming ? 1.5f : 1) * mult; points += p; lastPoints = p; mult = std::min(20.f, mult + .1f * k + (oncoming ? .1f : 0)); left = HOLD; showT = 1.1f; gap = g; say = oncoming ? "ONCOMING" : k > 2 ? "HAIR'S BREADTH" : k > 1 ? "CLOSE PASS" : "OVERTAKE"; } }
    else if (a > .5f) s.ahead = !me.ghost; }
  if (!passes) return GOING; left -= dt * (v < SLOWEST * .6f ? 3 : 1); return left <= 0 ? BANKED : GOING; }
