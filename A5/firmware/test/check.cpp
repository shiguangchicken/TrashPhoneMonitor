#include <initializer_list>
#include "../src/Logic.h"
#include <cassert>
#include <cstdio>
int main(){
 Pair p;p.request(1);assert(!p.poll(2,false,true));assert(!p.poll(3,false,false));assert(p.poll(4,false,true)==1);
 p.request(0);p.poll(1,false,false);assert(p.poll(15000,false,true)==-1);
 p.request(UINT32_MAX-100);assert(p.poll(5,true,false)==-1);
 puts("PASS pairing: stuck button, fresh edge, deadline, ARM, wrap");
 for(unsigned j=0;j<2;j++){
   uint32_t start=j?UINT32_MAX-999:0;
   for(int fault=0;fault<5;fault++){
     Interlock g;
     auto eval=[&](uint32_t t,bool r){g.tick(t+start,r,19500,24000,!r);};
     eval(0,true);eval(1199,true);assert(!g.phone);eval(1200,true);assert(g.phone&&!g.supply);
     eval(5000,true);assert(g.supply&&!g.armed);
     eval(5001,false);eval(5500,false);eval(5501,true);eval(5700,true);assert(!g.armed);
     eval(5800,false);eval(6300,false);eval(6400,true);eval(6479,true);assert(!g.armed);
     eval(6480,true);assert(g.armed);
     g.tick(start+6500,fault!=0,fault==1?17999:fault==2?21501:19500,fault==3?22199:fault==4?25501:24000,false);
     assert(!g.phone&&!g.armed&&!g.supply);
     eval(6600,true);eval(15000,true);assert(!g.armed);
   }
 }
 puts("PASS A5 10 interlock cases: PERMIT, bus, boost, startup, brownout, high ARM, debounce, wrap");
 // Interlock + motion: inject faults at a variety of phases, then keep ARM held.
 for(int fault=0;fault<4;fault++)for(unsigned j=0;j<100;j++){
   Motion x; Interlock g;
   const unsigned cut=2700+15*j;
   unsigned steps=0;
   for(unsigned t=0;t<cut+3500;t++){
     bool hit=t==cut;
     g.tick(t,t>=2501 && !(hit&&fault==0),hit&&fault==1?17500:20000,hit&&fault==2?25900:24000,t<2501 || (hit&&fault==3));
     int msg=t==2600?'S':t==2601?'U':(t>2601 && t%60==0?'u':-1);
     if(t==cut+2500)msg='S';
     if(t==cut+2501)msg='D';
     x.tick(t,g.supply,g.armed,true,msg);
     bool pulse=x.pulse(t,t*1000U);
     if(t<cut&&pulse)steps++;
     if(t>=cut)assert(!pulse&&!x.active&&!x.brakeRelease);
     if(t==cut&&fault!=3)assert(!g.phone&&!g.supply);
   }
   if(j>60)assert(steps>0);
 }
 puts("PASS 400 integrated interlock + motion faults including attempted restart with ARM held");
 for(unsigned gap:{1U,50U,100U,150U}){
   Interlock g;
   for(unsigned t=0;t<3000;t++)g.tick(t,false,20000,24000,true);
   for(unsigned t=0;t<=gap;t++)g.tick(3000+t,false,20000,24000,false);
   for(unsigned t=1;t<=3000;t++)g.tick(3000+gap+t,true,20000,24000,false);
   assert(g.armed==(gap<100));
   g.tick(7000,true,20000,24000,true);assert(!g.armed&&!g.supply);
 }
 puts("PASS SPDT travel, open circuit, simultaneous inputs");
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
    unsigned rev=9600;
    assert(pulses>=100*rev && pulses<101*rev);
    printf("PASS %c pulses=%u turns=%.4f ideal 1ms scheduler\n",c,pulses,double(pulses)/rev);
 }
 for(int j=0;j<1000;j++){
   uint32_t s=5000+j*1400;
   m.tick(s,true,false,true,-1);t(s+1,'S');t(s+2,j%2?'U':'D');
   for(int i=1;i<15;i++)t(s+2+i*60,j%2?'u':'d');
   assert(m.brakeRelease&&m.interval(s+842)==3333);
   t(s+843,'S');assert(!m.brakeRelease);t(s+1100,'S');assert(!m.enableV());
 }
 puts("PASS 1000 alternating tilt starts and stops");
}
