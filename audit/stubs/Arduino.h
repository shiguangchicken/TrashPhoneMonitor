#pragma once
#include <cstdint>
constexpr int HIGH=1, LOW=0, INPUT_PULLUP=2, OUTPUT=3;
static uint64_t us;
static int level[40], pulses[40];
static uint32_t micros(){ return us; }
static uint32_t millis(){ return us/1000; }
static void delay(unsigned ms){ us+=ms*1000; }
static void delayMicroseconds(unsigned n){ us+=n; }
static void pinMode(int i,int mode){ level[i]=mode==INPUT_PULLUP; }
static int digitalRead(int i){ return level[i]; }
static void digitalWrite(int i,int v){ level[i]=v; if(v) ++pulses[i]; }
static struct SerialStub {
  void begin(int){}
  void printf(const char*, unsigned long){}
} Serial;
