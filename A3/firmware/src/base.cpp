#include <Arduino.h>
#include <Wire.h>
#include "Logic.h"
Supply supply;
constexpr int PRE=25, MAIN=26, START=32, SAFE_N=33, AUX=27;
static int pdStatus(){
  Wire.beginTransmission(8);Wire.write((uint8_t)0);
  if(Wire.endTransmission(false)!=0 || Wire.requestFrom(8,1)!=1)return -1;
  return Wire.read();
}
void setup(){
  for(int i:{PRE,MAIN,AUX}){digitalWrite(i,LOW);pinMode(i,OUTPUT);}
  pinMode(START,INPUT_PULLUP);pinMode(SAFE_N,INPUT_PULLUP);
  Serial.begin(115200);Wire.begin(21,22,100000);Wire.setTimeOut(15);
}
void loop(){
  int st=pdStatus();
  // 82k / 10k dividers, two-point check against DMM during acceptance.
  int v=analogReadMilliVolts(34)*92/10,b=analogReadMilliVolts(35)*92/10;
  int w=analogReadMilliVolts(36)*92/10;
  bool ok=st>=0x6a && st<=0x6f && v>=18500 && v<=21600 && !digitalRead(SAFE_N);
  supply.tick(millis(),ok,!digitalRead(START),b>=17800 && b<=21600 && w>=17800 && w<=21600 &&
              (supply.run||(abs(v-b)<1200 && abs(v-w)<1200)));
  digitalWrite(PRE,supply.charging);digitalWrite(MAIN,supply.run);
  digitalWrite(AUX,supply.aux(millis()));
  static uint32_t last;
  if(millis()-last>500){last=millis();Serial.printf("PD=%02x IN=%d BUS=%d V=%d RUN=%d\n",st,v,b,w,supply.run);}
  delay(10);
}
