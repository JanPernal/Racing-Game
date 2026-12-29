// Playing with others: the account, rankings, and who else is on the road. Portable; the system's part (HTTPS, WebSocket, a safe place for the sign-in) is behind Link.
#pragma once
#include "profile.h"
#include <functional>
#include <memory>
// None of these calls waits for the network. Answers are picked up once per picture.
struct Link {
  virtual ~Link() = default; struct Reply { int id = 0, status = 0; std::string body; }; // status 0: nobody there
  virtual void ask(int id, const std::string& method, const std::string& url, const std::string& token, const std::string& body, bool json) = 0; virtual bool reply(Reply& r) = 0;
  struct Event { enum Kind { OPENED, TEXT, BYTES, CLOSED } kind = CLOSED; int code = 0; std::string data; }; // code: why it was closed, 0 unknown, below 1000 the answer to the attempt to open it
  virtual void open(const std::string& url, const std::string& token, int protocol) = 0; virtual void send(const std::string& data, bool text) = 0; virtual void close() = 0; virtual bool next(Event& e) = 0;
  virtual bool keep(const std::string& file, const std::string& secret) = 0; virtual std::string recall(const std::string& file) = 0; // so that only this user of the computer can read it; an empty secret removes it
};
std::unique_ptr<Link> openLink(); // net.mm, net_win.cpp
// Anonymous statistics: sums that wait in a small file until the server has them. There is no number or name for the player or the computer in it; the file remembers when it last counted, so the server need not know who comes back.
// What may be counted is listed in online/lib/tally.ts, the server leaves out the rest.
struct Tally {
  bool on = true, fresh = false; std::map<std::string, int> waiting; // fresh: the game has never sent anything from here
  void open(const std::string& path, int64_t now); void add(const std::string& what, int n = 1); void close(); // now: seconds since 1970; close: the game ended as it should
  std::string body(const std::string& version, int64_t now); void answer(int status); // body: what to send, empty if there is nothing
 private:
  std::string file; std::map<std::string, int> sent; int64_t last = -1; bool running = false; bool save() const;
};
class Online {
 public:
  static constexpr int PROTOCOL = 1, OTHERS = 4, STREET = 120; // the same number as in online/lib/game.ts; other players at most, and slots for the cars of everyday traffic that others drive through
  static const char* const SERVER; // server.txt next to the settings names another
  void start(std::unique_ptr<Link> l, const std::string& home); bool possible() const { return link && !web.empty(); }
  void update(double now, Profile& p); // once per picture; now: seconds of a clock that never jumps
  // account
  enum Sign { OUT, ASKING, WAITING, IN }; Sign sign = OUT; std::string user, name, code, page, note; bool changed = false; // code: to be compared with the page that the browser shows; page: to be opened; note: for the player; changed: another account, or none, is signed in now
  Tally tally; std::string version; // version: of the game, for the statistics
  void signIn(); void signOut(); void push() { soon = true; } // push: the profile has news worth sending now
  // rankings
  struct Place { int rank, level, car; double value; std::string name; int icon = -1; }; struct Table { std::vector<Place> places; int own = 0; double asked = -99; bool here = false; }; const Table& table(const std::string& board); void begin(const std::string& board); void finish(double value, int car, int cars); bool timed() const { return running; }
  // the others
  struct Rival { int id = 0, level = 1, car = 0, paint = 0, glow = 0, icon = 0, banner = 0; std::string name; double heard = -99; bool away = true, racing = false; f3 p{0, 0, 0}, f{0, 0, -1}; }; std::map<int, Rival> rivals; int me = 0, most = 5; bool live = false, wanted = false; std::vector<std::pair<std::string, std::string>> told; // told: news for the player, title and line; away: in a menu or just put somewhere, nobody can touch them
  void join(); void leave(); void look(int car, int paint, int glow, int icon = 0, int banner = 0); /* icon, banner: see badges.h */ void say(const std::string& line); double clock() const { return time * 1000 + offset; } // of the server, in ms
  struct Race { enum { NONE, GATHER, RUN } phase = NONE; bool ring = false, set = false; int host = 0; double at = 0; std::vector<int> in; std::map<int, double> done; bool has(int id) const { return std::find(in.begin(), in.end(), id) != in.end(); } } race; // set: the grid has just been called; at: when it closes or starts, by clock()
  struct Shape { bool ok = false; CarSpec spec; int model = 0, body = 0; f3 color{1, 1, 1}; }; std::function<Shape(const Rival&)> dress; std::function<Shape(int)> vehicle; // what the numbers of a car mean
  void tell(const World& w, int street, bool away, bool racing, bool still); void place(World& w, int slots, bool racing, bool street, std::vector<int>& jumped); int near(f3 p, float range, bool street = false) const; // near: how many others are around, with street only those who bring traffic along; street: index of the first own traffic car; slots: of the first car set aside for the others; jumped: those that did not get there by driving; still: the car stands while its driver reads a menu
 private:
  std::unique_ptr<Link> link; std::string web, wire, file, token, device; double time = 0, offset = 0, until = 0, nextAsk = 0, wait = 3, syncAt = 0, retryAt = 0, sayAt = 0, streetAt = 0, tallyAt = -1, pingAt = 0, checkAt = 0; bool opening = false, syncing = false, soon = false, checking = false, asking = false, telling = false, met = false; int tries = 0, pings = 0, round = 0, sent = -1, sending = -1; std::vector<std::pair<double, double>> trips; std::string lookLine;
  std::map<std::string, Table> tables; std::string run; bool running = false, held = false; double heldValue = 0; int heldCar = 0, heldCars = 0;
  struct State { double at = 0; f3 p, v; simd_quatf q; float turn = 0, steer = 0, rpm = 0; uint8_t flags = 0; int8_t gear = 1; bool fresh = false; }; std::map<int, State> states; struct Street { double at = 0, heard = 0; f3 p, v; simd_quatf q; int body = 0; uint16_t color = 0; uint8_t flags = 0; bool fresh = false; int slot = -1; }; std::map<int, Street> streets;
  void ask(int kind, const std::string& method, const std::string& path, const std::string& body = "", bool json = false); void answer(const Link::Reply& r, Profile& p); void heard(const std::string& line); void bytes(const std::string& d); void out(); void gone(); void write(); double when(uint32_t ms) const;
};
