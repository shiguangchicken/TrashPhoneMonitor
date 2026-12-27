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
// OFF and ARM are separate active-high optocouplers. A floating pair is never OFF.
struct Interlock {
  bool tracking=false,armed=false,lowSeen=false,lowTiming=false,highTiming=false;
  uint32_t goodAt=0,lowAt=0,highAt=0,gapAt=0;
  bool supply=false,phone=false,gap=false;
  void tick(uint32_t t,bool permit,int bus,int boost,bool off){
    if((permit && off) || bus<18000 || bus>21500 || boost<22200 || boost>25500){
      *this=Interlock();return;
    }
    if(!off && !permit){
      if(!gap){gap=true;gapAt=t;}
      lowTiming=highTiming=false;
      if(armed || t-gapAt>=100)*this=Interlock();
      return;
    }
    gap=false;
    if(!tracking){goodAt=t;tracking=true;}
    phone=t-goodAt>=1200;
    supply=t-goodAt>=2000;
    if(!supply)return;
    if(off){
      armed=false;highTiming=false;
      if(!lowTiming){lowTiming=true;lowAt=t;}
      if(t-lowAt>=500)lowSeen=true;
    }else{
      lowTiming=false;
      if(!highTiming){highTiming=true;highAt=t;}
      if(lowSeen && t-highAt>=80){armed=true;lowSeen=false;}
    }
  }
};
