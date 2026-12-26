#include <cassert>
#include "../src/Motion.h"
int main(){
  Motion m;
  m.receive('U',0);assert(!m.run(1,true,true).tilt);
  m.receive('S',1);
  m.receive('L',5);assert(m.run(304,true,true).pan==-1);
  assert(!m.run(305,true,true).pan);
  m.receive('S',307);m.receive('R',310);assert(m.run(311,true,true).pan==1);
  assert(!m.run(312,false,true).pan);
  m.receive('R',313);assert(!m.run(313,true,true).pan);
  m.receive('S',320);
  for(uint32_t t=400;t<200400;t+=80){
    m.receive('U',t);auto a=m.run(t,true,true);assert(a.pan==0&&a.tilt==1);
  }
  m.receive('D',200410);assert(m.run(200411,true,true).tilt==-1);
  assert(!m.run(200412,true,false).tilt);
  m.receive('S',UINT32_MAX-40);m.receive('U',UINT32_MAX-20);
  assert(m.run(4,true,true).tilt==1);
  assert(!m.run(279,true,true).tilt);
  m.receive('S',310);m.receive('?',315);auto a=m.run(320,true,true);
  assert(!a.tilt&&!a.pan);
}
