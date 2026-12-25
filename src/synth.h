// Portable sound engine: no samples, no platform code. The game writes AudioParams from its own thread; the platform's audio
// callback calls Synth::render(), which never allocates or locks.
#pragma once
#include <atomic>
#include <memory>
enum EngineKind { ENG_TURBO6, ENG_FLAT4, ENG_V8, ENG_HIGH4, ENG_V10, ENG_KEI3, ENG_DIESEL, ENG_ELECTRIC, ENG_KINDS };
struct RivalVoice { std::atomic<float> rpm{900}, load{0}, vol{0}, pan{0}; std::atomic<int> kind{0}; };  // rpm already carries the Doppler shift
struct AudioParams {
  std::atomic<int> kind{ENG_TURBO6}; std::atomic<float> rpm{900}, load{0}, speed{0}, slip{0}, scrape{0}, rush{0}; // rush: extra wind and road noise at speed
  RivalVoice rivals[3];
  std::atomic<float> rain{1}, wet{1};                 // falling rain, wet road
  std::atomic<float> tunnel{0}, city{0}, forest{0};   // surroundings, 0 to 1: reverb and ambience
  std::atomic<float> cabin{0};                        // 1: listener inside the car
  std::atomic<int> impacts{0}, shifts{0}, beeps{0}, ticks{0}, thunder{0}, smashes{0}, pops{0};  // counters: one more means play it once
  std::atomic<int> smashKind{0}; std::atomic<float> smashGain{0}, popGain{0};  // something at the roadside broke: 1 rail, 2 masonry, 3 wood, 4 cabinet
  std::atomic<float> impactGain{0}, beepHz{0}, thunderDist{0}; std::atomic<int> clicks{0}; std::atomic<float> horn{0}, gas{0}; // the indicator's relay, the horn, nitrous oxide flowing
  std::atomic<float> master{.8f}, volEngine{1}, volFx{1}, volAmbience{1}, volMusic{0}, mood{.3f};  // mood: how much of the music plays, 0 pad only to 1 everything
};
class Synth {
 public:
  Synth(AudioParams* p, float sampleRate); ~Synth();
  void render(float* left, float* right, int count);
 private:
  struct Impl; std::unique_ptr<Impl> d;
};
