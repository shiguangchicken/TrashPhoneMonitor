#pragma once
#include <deque>
struct BluetoothSerial {
  std::deque<char> queue;
  bool online=true;
  void (*request)(uint32_t)=nullptr;
  int reply=-1;
  void begin(const char*){}
  void enableSSP(){}
  void onConfirmRequest(void (*cb)(uint32_t)){ request=cb; }
  void confirmReply(bool ok){ reply=ok; }
  bool hasClient(){return online;}
  bool available(){return !queue.empty();}
  int read(){char ch=queue.front();queue.pop_front();return ch;}
};
