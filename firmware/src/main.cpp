// Classic ESP32-WROOM-32; Arduino-ESP32 2.x. A1 bench prototype.
#include <Arduino.h>
#include <BluetoothSerial.h>
#include "Motion.h"

BluetoothSerial btPort;
Motion motion;
constexpr int ARM_N=32, PAIR_N=33;
struct Axis {
  const int step,dir,enableN;
  uint32_t lastStep;
  int previous;
  void begin(){
    pinMode(enableN,OUTPUT); digitalWrite(enableN,HIGH);
    pinMode(step,OUTPUT); digitalWrite(step,LOW); pinMode(dir,OUTPUT);
  }
  void drive(int direction){
    uint32_t now=micros();
    if(direction!=previous){
      digitalWrite(enableN,HIGH);
      digitalWrite(dir,direction>0?HIGH:LOW);
      if(direction)digitalWrite(enableN,LOW);
      lastStep=now;previous=direction;return;
    }
    if(direction && uint32_t(now-lastStep)>=2000){
      lastStep=now;
      digitalWrite(step,HIGH);delayMicroseconds(4);digitalWrite(step,LOW);
    }
  }
};
Axis yawAxis{25,26,27,0,0}, pitchAxis{18,19,23,0,0};
volatile bool confirm=false;
volatile uint32_t confirmAt=0;

void setup(){
  pinMode(ARM_N,INPUT_PULLUP);pinMode(PAIR_N,INPUT_PULLUP);
  yawAxis.begin();pitchAxis.begin();
  Serial.begin(115200);
  btPort.enableSSP();
  btPort.onConfirmRequest([](uint32_t number){
    Serial.printf("Check code %06lu then press PAIR within 15s with ARM open\n",(unsigned long)number);
    confirmAt=millis();confirm=true;
  });
  btPort.begin("TPM-A1");
}
void loop(){
  uint32_t now=millis();
  bool armed=digitalRead(ARM_N)==LOW;
  if(confirm){
    bool ok=!armed && digitalRead(PAIR_N)==LOW;
    if(ok||armed||now-confirmAt>=15000){
      btPort.confirmReply(ok);confirm=false;
    }
  }
  bool connected=btPort.hasClient();
  for(int i=0;i<32&&btPort.available();i++)motion.receive(btPort.read(),now);
  Drive demand=motion.run(now,armed,connected);
  yawAxis.drive(demand.pan);
  pitchAxis.drive(demand.tilt);
  delay(1);
}
