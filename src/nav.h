#pragma once
#include "track.h"
// Finds the way from one point of the road network to another and turns it into directions.
struct Nav {
  struct Turn { float at; int dir; std::string onto; };  // at: metres along the route; dir -2 sharp left .. 2 sharp right, 0 keep going
  std::vector<f3> path; std::vector<float> along, lane; /* lane: how far beside the middle of the road one drives, + to the right */ std::vector<Turn> turns; f3 goal{0, 0, 0}; std::string goalName; bool active = false;
  void build(const Net& net);
  bool route(f3 from, f3 to, f3 heading = {0, 0, 0}); void clear() { active = false; path.clear(); along.clear(); lane.clear(); turns.clear(); }
  void follow(f3 p, f3 heading);          // call often: tracks progress, finds a new way when the driver leaves the route, ends on arrival
  // The way ahead as the arrows on the road show it, from just in front of the car: along the route if there is one, along `race`, or along the road one is on.
  struct Mark { f3 p, t; float s, want; uint64_t id; }; // want: the fastest one can be there and still make every bend and stop after it; s: metres ahead; id: stays the same while the mark is ahead
  struct Stop { f3 p; float v; };                       // something on the way: how fast one may be there
  std::vector<Mark> ahead(const Net& N, const Track* race, f3 p, f3 heading, float range, float mu, float slow, const std::vector<Stop>& stops = {}, int on = -1) const; // on: the road it was on a moment ago, to which it keeps where others cross
  static int pace(float v, float want) { return v > want * 1.03f + .5f ? 2 : v > want * .90f ? 1 : 0; } // 0 there is room to accelerate, 1 hold this speed, 2 brake
  float left() const { return along.empty() ? 0 : along.back() - done; } float done = 0; bool arrived = false;
  const Turn* next() const { for (auto& t : turns) if (t.at > done - 4) return &t; return nullptr; }
 private:
  struct Node { f3 p; int road; std::vector<std::pair<int, float>> to; }; std::vector<Node> n; const Net* net = nullptr; size_t at = 0; int lost = 0;
  int closest(f3 p) const;
};
