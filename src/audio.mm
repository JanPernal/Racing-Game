#include "audio.h"
#import <AVFAudio/AVFAudio.h>
namespace { AVAudioEngine* eng; Synth* syn; }
void startAudio(AudioParams* p) {
  eng = [AVAudioEngine new]; double sr = [eng.outputNode outputFormatForBus:0].sampleRate; if (sr < 8000) sr = 48000; syn = new Synth(p, float(sr)); AVAudioFormat* f = [[AVAudioFormat alloc] initStandardFormatWithSampleRate:sr channels:2]; Synth* s = syn;
  AVAudioSourceNode* src = [[AVAudioSourceNode alloc] initWithFormat:f renderBlock:^OSStatus(BOOL* silence, const AudioTimeStamp* t, AVAudioFrameCount n, AudioBufferList* o) { s->render((float*)o->mBuffers[0].mData, (float*)o->mBuffers[o->mNumberBuffers > 1 ? 1 : 0].mData, int(n)); return noErr; }];
  [eng attachNode:src]; [eng connect:src to:eng.mainMixerNode format:f]; NSError* e = nil;
  [NSNotificationCenter.defaultCenter addObserverForName:AVAudioEngineConfigurationChangeNotification object:eng queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification*) { NSError* e2 = nil; if (!eng.running && ![eng startAndReturnError:&e2]) NSLog(@"audio unavailable: %@", e2); }]; // headphones plugged in or out: the mixer resamples, just restart
  if (![eng startAndReturnError:&e]) NSLog(@"audio unavailable: %@", e); }
void stopAudio() { [eng stop]; }
