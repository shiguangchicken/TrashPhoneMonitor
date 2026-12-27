#pragma once
#include <stdint.h>
struct Pair {
  uint32_t since=0;
  bool pending=false,up=false;
  void request(uint32_t t){pending=true;since=t;up=false;}
  int poll(uint32_t t,bool arm,bool down){
    if(!pending)return 0;
    if(arm || t-since>=15000){pending=false;return -1;}
    if(!down)up=true;
    if(up && down){pending=false;return 1;}
    return 0;
  }
};
struct Motion {
  bool sawOpen=false,ready=false,neutral=false,brakeRelease=false,holding=false;
  char active=0;
  uint32_t last=0,began=0,holdAt=0,stepAt=0;
  bool tilt()const{return active=='U'||active=='D';}
  bool enableV()const{return holding||tilt();}
  bool enableH()const{return active=='L'||active=='R';}
  void stop(uint32_t t){
    if(tilt()){holding=true;holdAt=t;}
    active=0;neutral=false;brakeRelease=false;
  }
  void tick(uint32_t t,bool power,bool arm,bool client,int in){
    if(holding && t-holdAt>=250)holding=false;
    if(!power){sawOpen=ready=false;stop(t);holding=false;return;}
    if(!arm){sawOpen=true;ready=false;stop(t);return;}
    if(!sawOpen||!client){ready=false;stop(t);return;}
    if(ready && t-last>=240){stop(t);ready=false;return;}
    if(in>=0){
      if(in=='S'){
        stop(t);ready=true;neutral=!holding;last=t;
      }else if(in=='.'){
        if(active)stop(t);
        if(ready)last=t;
      }else if(ready && neutral && !holding && !active &&
               (in=='L'||in=='R'||in=='U'||in=='D')){
        active=in;neutral=false;began=last=t;
      }else if(active && in==active+32){last=t;}
      else {stop(t);ready=false;}
    }
    brakeRelease=tilt() && t-began>=100;
  }
  uint32_t interval(uint32_t t)const{
    if(!active)return 0;
    uint32_t warm=tilt()?350:20;
    if(t-began<warm)return 0;
    uint32_t ramp=t-began-warm;
    uint32_t maxHz=300;
    return 1000000/(ramp>=350?maxHz:40+(maxHz-40)*ramp/350);
  }
  bool pulse(uint32_t t,uint32_t us){
    uint32_t d=interval(t);
    if(!d){stepAt=us;return false;}
    if(us-stepAt<d)return false;
    stepAt=us-stepAt<d+1000?stepAt+d:us;return true;
  }
};
struct Supply {
  bool ok=false,pressed=false,charging=false,run=false;
  uint32_t goodAt=0,preAt=0,runAt=0;
  bool aux(uint32_t t)const{return run && t-runAt>=200;}
  void tick(uint32_t t,bool contract,bool button,bool charged){
    if(!contract){ok=charging=run=false;pressed=button;return;}
    if(!ok){goodAt=t;ok=true;pressed=button;}
    if(!pressed && button && !run && !charging && t-goodAt>=1000){
      charging=true;preAt=t;
    }
    pressed=button;
    if(charging && !run && t-preAt>=2500)charging=false;
    if(charging && !run && t-preAt>=1200 && charged){runAt=t;run=true;}
    if(run && !charged){run=charging=false;}
  }
};
