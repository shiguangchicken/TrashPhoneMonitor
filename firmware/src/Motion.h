#pragma once
#include <stdint.h>

// A1: both joints are continuous. Steps are velocity commands, never an angle.
struct Drive { int pan, tilt; };
struct Motion {
  char cmd = 'S';
  uint32_t seen = 0;
  bool ready = false;
  void receive(char c, uint32_t now) {
    if(c=='S') ready=true;
    cmd = ready && (c=='L'||c=='R'||c=='U'||c=='D') ? c : 'S';
    seen = now;
  }
  Drive run(uint32_t now, bool armed, bool connected) {
    if(!armed || !connected || uint32_t(now-seen)>=300) {
      cmd='S';ready=false;
    }
    return {cmd=='L' ? -1 : cmd=='R' ? 1 : 0, cmd=='D' ? -1 : cmd=='U' ? 1 : 0};
  }
};
