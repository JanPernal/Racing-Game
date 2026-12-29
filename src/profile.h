// What a player has done: experience, roads found, best times, achievements; and the points for overtaking. Portable, without any drawing.
#pragma once
#include "physics.h"
#include <map>
#include <set>
// The file is text, one fact per line, and the server keeps the same text. Two versions of it always merge without losing anything: totals are counted per copy of the game and only grow, bests only get better, roads and achievements are sets. Lines that this version does not know are kept as they are.
struct Profile {
  static constexpr int FORMAT = 1; static constexpr float PIECE = 50; // metres of road that count as found together
  struct Road { int n = 0; std::vector<bool> on; int found = 0; };
  struct News { std::string title, line; int xp; }; // to be shown to the player
  std::string device, owner; /* owner: the account it belongs to, empty while signed out */ std::map<std::string, std::map<std::string, double>> sums; std::map<std::string, double> low, high; std::map<std::string, Road> roads; std::set<std::string> done; std::vector<std::string> other; int version = 0; std::vector<News> news; // version goes up with every change
  Profile();
  bool parse(const std::string& text); std::string text() const; bool load(const std::string& file); bool save(const std::string& file) const; void merge(const Profile& o);
  double sum(const std::string& k) const; void add(const std::string& k, double v); bool best(const std::string& k, double v, bool lower); double has(const std::string& k, double none = 0) const; // best: true if it is a new one
  void gain(int xp, const std::string& title, const std::string& line = "");
  static int needed(int level) { return 1000 + 250 * (level - 1); } /* from this level to the next */ static int level(double xp, double* into = nullptr); int level() const { return level(sum("xp")); }
  // the map
  void chart(const Net& n); void drove(int road, float s); bool knows(int road, float s) const; float found() const { return total ? float(got) / float(total) : 0; } int named() const { return names; } int namedAll() const { return namesAll; } // chart: once, before the others
  struct Goal { const char *key, *name, *how; int xp; const char* what; double at; bool secret = false; }; /* secret: the player is not told what it takes before it is done */ static const std::vector<Goal>& goals(); double reached(const Goal& g) const; void award(); // reached: how far along, in the units of `at`; award: hands out whatever has been earned
 private:
  struct Known { std::string key, name; int n = 0; Road* r = nullptr; bool side = false; }; std::vector<Known> known; int total = 0, got = 0, names = 0, namesAll = 0, lastRoad = -1, lastPiece = -1; std::map<std::string, std::pair<int, int>> byName; void count(); // byName: pieces found and pieces there are
};
// Points for passing traffic closely and fast, and for drifting. Both raise the multiplier; the run is banked when nothing has happened for a while and lost in a crash.
struct Overtaking {
  static constexpr float SLOWEST = 22, HOLD = 7; double points = 0, lastPoints = 0; float mult = 1, left = 0, showT = 0, gap = 0; int passes = 0, close = 0, against = 0, drifts = 0; float driftT = 0, driftM = 0, slid = 0; double driftPoints = 0; bool drifting = false; std::string say; bool lost = false; // left: seconds until the run is banked; gap: of the last pass, -1 after a drift; against: oncoming cars passed; driftT, driftM: seconds and metres of the drift going on; drifting: it is long enough to count; slid: metres of a drift that has just ended well, for one step
  enum End { GOING, BANKED, LOST }; End step(const World& w, float dt, bool hit); void clear() { *this = {}; } void forget() { for (auto& s : seen) s.ahead = false; } /* time has passed that was not driven */ bool running() const { return passes > 0 || drifts > 0; }
  static float worth(float gap); // 0 when it was not close enough to count
 private:
  struct Seen { float rest = 0; f3 p{0, 0, 0}; bool ahead = false, driven = false; }; std::vector<Seen> seen; std::vector<f3> trail; float driftRest = 0; bool circling(f3 p); void drift(const Car& me, float v, f3 way, float dt);
};
