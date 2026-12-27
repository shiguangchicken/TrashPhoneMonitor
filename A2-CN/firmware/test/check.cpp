#include <initializer_list>
#include "../src/Logic.h"
#include <cassert>
#include <cstdio>
int main(){
 Pair p;p.request(1);assert(!p.poll(2,false,true));assert(!p.poll(3,false,false));assert(p.poll(4,false,true)==1);
 p.request(0);p.poll(1,false,false);assert(p.poll(15000,false,true)==-1);
 p.request(UINT32_MAX-100);assert(p.poll(5,true,false)==-1);
 puts("PASS pairing: stuck button, fresh edge, deadline, ARM, wrap");
 Supply b;b.tick(0,true,false,false);b.tick(999,true,true,false);assert(!b.charging);
 b.tick(1000,true,false,false);b.tick(1001,true,true,false);assert(b.charging&&!b.run);
 b.tick(3501,true,true,true);assert(!b.run&&!b.charging);
 b.tick(3600,true,false,false);b.tick(3601,true,true,false);b.tick(4801,true,true,true);assert(b.run);
 b.tick(4802,false,true,true);assert(!b.run&&!b.charging);
 b.tick(4803,true,true,true);b.tick(8000,true,true,true);assert(!b.run);
 Supply delay;delay.tick(0,true,false,false);delay.tick(1200,true,true,false);delay.tick(3400,true,false,true);
 assert(delay.run&&!delay.aux(3599)&&delay.aux(3600));delay.tick(3601,true,false,false);assert(!delay.run);
 puts("PASS start delay, shorted precharge, contract loss, stuck start");
 Motion m;
 auto t=[&](uint32_t ms,int c){m.tick(ms,true,true,true,c);};
 t(0,'S');t(1,'U');assert(!m.active);
 m.tick(2,true,false,true,-1);t(3,'S');t(4,'R');assert(m.enableH());
 t(355,'r');assert(!m.active);t(356,'R');assert(!m.active);
 t(357,'S');t(358,'L');t(359,'?');t(360,'L');assert(!m.active);
 t(361,'S');t(362,'l');assert(!m.active);
 t(363,'S');t(364,'U');assert(m.enableV()&&!m.brakeRelease);
 t(464,'u');assert(m.brakeRelease&&!m.interval(464));
 t(650,'u');t(714,'u');assert(m.interval(714)>0);
 t(715,'S');assert(!m.brakeRelease&&m.enableV());
 t(716,'R');assert(!m.active);
 t(965,'S');assert(!m.enableV());t(966,'L');assert(m.enableH());
 m.tick(967,true,true,false,'R');assert(!m.active);
 t(968,'R');assert(!m.active);t(969,'S');t(970,'L');m.tick(971,true,false,true,-1);assert(!m.active);
 t(972,'S');t(973,'U');m.tick(974,false,true,true,-1);assert(!m.enableV()&&!m.brakeRelease);
 puts("PASS boot inhibit, late frame, invalid frame, held button, brake order, axis interlock, disconnect, power and ARM");
 for(char c:{'L','R','U','D'}){
    Motion d;uint32_t start=UINT32_MAX-500;
    d.tick(start-1,true,false,true,-1);d.tick(start,true,true,true,'S');
    unsigned pulses=0;
    for(uint32_t i=1;i<=3201000;i++){
      d.tick(start+i,true,true,true,i==1?c:(i%60==0?c+32:-1));
      if(d.pulse(start+i,(start+i)*1000U))pulses++;
      assert(!(d.enableH()&&d.enableV()));
    }
    unsigned rev=d.tilt()?6400:16000;
    assert(pulses>=100*rev && pulses<101*rev);
    printf("PASS %c pulses=%u turns=%.4f ideal 1ms scheduler\n",c,pulses,double(pulses)/rev);
 }
 for(int j=0;j<1000;j++){
   uint32_t s=5000+j*1400;
   m.tick(s,true,false,true,-1);t(s+1,'S');t(s+2,j%2?'U':'D');
   for(int i=1;i<15;i++)t(s+2+i*60,j%2?'u':'d');
   assert(m.brakeRelease&&m.interval(s+842)==5000);
   t(s+843,'S');assert(!m.brakeRelease);t(s+1100,'S');assert(!m.enableV());
 }
 puts("PASS 1000 alternating tilt starts and stops");
}
