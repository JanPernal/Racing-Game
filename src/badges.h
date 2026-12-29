// Profile pictures and banners: drawn from shapes, not from files, so that they are sharp at any size and need nothing from the graphics card. Portable; the website gets the same drawings as SVG (game_test --badges folder).
#pragma once
#include "profile.h"
// A badge is known by its number, to other players and to the server too: new ones only go to the end.
struct Badge { const char *key, *name; int level; const char* goal; }; // level: from which on a player has it, 0: from the start; goal: or the achievement that brings it
const std::vector<Badge>& badges(bool banner); bool owns(const Profile& p, bool banner, int k); int worn(const Profile& p, bool banner); void wear(Profile& p, bool banner, int k, int64_t now); // now: seconds since 1970
std::string rewards(const std::string& goal, int level); // what an achievement (or, without one, a level) brings, for the player to read; empty: nothing
// A picture is 100 units wide and high, a banner 400 by 100. Either a round thing (r > 0) that the interface can draw by itself, or triangles and their edge, which is softened over a pixel.
struct Shape { f2 c{0, 0}; float r = 0, inner = 0; f4 top, bottom; float y0 = 0, y1 = 1; std::vector<f2> tri, edge, out; f4 at(float y) const { return top + (bottom - top) * clampf((y - y0) / std::max(y1 - y0, .01f), 0, 1); } }; // inner: of a ring, as a share of r; edge: the outline, out: the way out of the shape there
const std::vector<Shape>& badgeArt(bool banner, int k); std::string badgeSvg(bool banner, int k);
