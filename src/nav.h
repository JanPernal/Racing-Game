#pragma once
#include "track.h"
// Finds the way from one point of the road network to another and turns it into directions.
struct Nav {
  struct Turn { float at; int dir; std::string onto; };  // at: metres along the route; dir -2 sharp left .. 2 sharp right, 0 keep going
  std::vector<f3> path; std::vector<float> along; std::vector<Turn> turns; f3 goal{0, 0, 0}; std::string goalName; bool active = false;
  void build(const Net& net);
  bool route(f3 from, f3 to, f3 heading = {0, 0, 0}); void clear() { active = false; path.clear(); along.clear(); turns.clear(); }
  void follow(f3 p, f3 heading);          // call often: tracks progress, finds a new way when the driver leaves the route, ends on arrival
  float left() const { return along.empty() ? 0 : along.back() - done; } float done = 0; bool arrived = false;
  const Turn* next() const { for (auto& t : turns) if (t.at > done - 4) return &t; return nullptr; }
 private:
  struct Node { f3 p; int road; std::vector<std::pair<int, float>> to; }; std::vector<Node> n; const Net* net = nullptr; size_t at = 0; int lost = 0;
  int closest(f3 p) const;
};
