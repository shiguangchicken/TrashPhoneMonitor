#include <Arduino.h>
#include <Preferences.h>
#include <esp_bt_main.h>
#include <esp_bt_device.h>
#include <esp_gap_bt_api.h>
#include <esp_spp_api.h>
#include "Logic.h"
constexpr int OFF_OK=32,PAIR=33,PERMIT=21,BRAKE=22,HS=25,HD=26,HE=27,VS=18,VD=19,VE=23;
struct Frame { uint32_t t; int ch; };
QueueHandle_t rx;
SemaphoreHandle_t lockBT;
Motion motion;
Interlock gate;
static volatile uint32_t permitDrops=0;
static uint32_t acceptedDrops=0;
bool inOff(){return digitalRead(OFF_OK) && !digitalRead(PERMIT);}
void IRAM_ATTR permitLost(){++permitDrops;}
constexpr int PHONE=17, BUS=34, BOOST=35;
int busMV=0, boostMV=0;
static int sense(int pin){return analogReadMilliVolts(pin)*11;}
Pair pairing;
Preferences store;
uint8_t allowed[6],candidate[6];
bool enrolled=false,approved=false;
uint32_t channel=0;
volatile bool lost=true,overflow=false;
void gap(esp_bt_gap_cb_event_t e,esp_bt_gap_cb_param_t *p){
  xSemaphoreTake(lockBT,portMAX_DELAY);
  if(e==ESP_BT_GAP_CFM_REQ_EVT){
    auto &r=p->cfm_req;
    if(enrolled||pairing.pending||!inOff()||approved)
      esp_bt_gap_ssp_confirm_reply(r.bda,false);
    else {
      memcpy(candidate,r.bda,6);pairing.request(millis());
      Serial.printf("Verify %06u then release and press PAIR within 15 s\n",unsigned(r.num_val));
    }
  }else if(e==ESP_BT_GAP_AUTH_CMPL_EVT && approved &&
           !memcmp(candidate,p->auth_cmpl.bda,6)){
    approved=false;
    if(!enrolled && inOff() && p->auth_cmpl.stat==ESP_BT_STATUS_SUCCESS &&
       store.putBytes("addr",candidate,6)==6){
      memcpy(allowed,candidate,6);enrolled=true;
      esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE,ESP_BT_NON_DISCOVERABLE);
    }
  }else if(e==ESP_BT_GAP_PIN_REQ_EVT){
    esp_bt_pin_code_t code={};esp_bt_gap_pin_reply(p->pin_req.bda,false,0,code);
  }
  xSemaphoreGive(lockBT);
}
void spp(esp_spp_cb_event_t e,esp_spp_cb_param_t *p){
  xSemaphoreTake(lockBT,portMAX_DELAY);
  if(e==ESP_SPP_INIT_EVT){
    esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE,enrolled?ESP_BT_NON_DISCOVERABLE:ESP_BT_GENERAL_DISCOVERABLE);
    esp_spp_start_srv(ESP_SPP_SEC_AUTHENTICATE|ESP_SPP_SEC_ENCRYPT,ESP_SPP_ROLE_SLAVE,0,"TPM-A2");
  }else if(e==ESP_SPP_SRV_OPEN_EVT && p->srv_open.status==ESP_SPP_SUCCESS){
    auto &r=p->srv_open;
    if(channel || !enrolled || memcmp(allowed,r.rem_bda,6))esp_spp_disconnect(r.handle);
    else {xQueueReset(rx);channel=r.handle;lost=true;}
  }else if(e==ESP_SPP_CLOSE_EVT && channel==p->close.handle){
    channel=0;lost=true;xQueueReset(rx);
  }else if(e==ESP_SPP_DATA_IND_EVT && channel && p->data_ind.handle==channel){
    auto &r=p->data_ind;
    Frame f{millis(),r.len==1?int(r.data[0]):255};
    if(!xQueueSend(rx,&f,0))overflow=true;
  }
  xSemaphoreGive(lockBT);
}
void setup(){
  for(int pin:{HE,VE}){digitalWrite(pin,HIGH);pinMode(pin,OUTPUT);digitalWrite(pin,HIGH);}
  for(int pin:{HS,VS,HD,VD,BRAKE,16,PHONE}){pinMode(pin,OUTPUT);digitalWrite(pin,LOW);}
  pinMode(OFF_OK,INPUT);pinMode(PAIR,INPUT_PULLUP);
  pinMode(PERMIT,INPUT);attachInterrupt(digitalPinToInterrupt(PERMIT),permitLost,FALLING);
  Serial.begin(115200);rx=xQueueCreate(8,sizeof(Frame));lockBT=xSemaphoreCreateMutex();
  if(!rx||!lockBT||!store.begin("tpm2",false))abort();
  enrolled=store.getBytesLength("addr")==6 && store.getBytes("addr",allowed,6)==6;
  if(!btStart())abort();
  ESP_ERROR_CHECK(esp_bluedroid_init());ESP_ERROR_CHECK(esp_bluedroid_enable());
  ESP_ERROR_CHECK(esp_bt_gap_register_callback(gap));
  esp_bt_io_cap_t io=ESP_BT_IO_CAP_IO;
  ESP_ERROR_CHECK(esp_bt_gap_set_security_param(ESP_BT_SP_IOCAP_MODE,&io,1));
  ESP_ERROR_CHECK(esp_bt_dev_set_device_name("TPM-A2"));
  ESP_ERROR_CHECK(esp_spp_register_callback(spp));ESP_ERROR_CHECK(esp_spp_init(ESP_SPP_MODE_CB));
}
void loop(){
  static uint32_t sampled;
  uint32_t now=millis();
  if(now-sampled>=5){
    sampled=now;busMV=sense(BUS);boostMV=sense(BOOST);
  }
  bool request=!inOff();
  uint32_t observed=permitDrops;
  if(observed!=acceptedDrops && !inOff())gate=Interlock();
  gate.tick(now,digitalRead(PERMIT),busMV,boostMV,digitalRead(OFF_OK));
  acceptedDrops=observed;
  digitalWrite(PHONE,gate.phone);
  bool arm=gate.armed,ok=gate.supply,client=false;
  Frame f{0,-1};
  if(xSemaphoreTake(lockBT,2)){
    int answer=pairing.poll(millis(),request,!digitalRead(PAIR));
    if(answer){
      approved=answer>0;
      esp_bt_gap_ssp_confirm_reply(candidate,approved);
    }
    if(approved && (request||millis()-pairing.since>30000))approved=false;
    client=channel && !lost && !overflow;
    lost=overflow=false;
    if(!client || !arm || !ok || uxQueueMessagesWaiting(rx)>1){xQueueReset(rx);client=false;}
    else if(xQueueReceive(rx,&f,0) && millis()-f.t>100)client=false;
    xSemaphoreGive(lockBT);
  }
  uint32_t t=millis();
  motion.tick(t,ok,arm,client,f.ch);
  if(!motion.brakeRelease)digitalWrite(BRAKE,LOW);
  digitalWrite(HE,!motion.enableH());digitalWrite(VE,!motion.enableV());
  if(motion.active){
    digitalWrite(motion.tilt()?VD:HD,motion.active=='U'||motion.active=='R');
    if(motion.brakeRelease)digitalWrite(BRAKE,HIGH);
    if(motion.pulse(t,micros())){
      int s=motion.tilt()?VS:HS;digitalWrite(s,HIGH);delayMicroseconds(5);digitalWrite(s,LOW);
    }
  }
  static uint32_t kick;
  if(gate.armed && acceptedDrops==permitDrops && digitalRead(PERMIT) && t-kick>=20){digitalWrite(16,HIGH);delayMicroseconds(4);digitalWrite(16,LOW);kick=t;}
  delay(1);
}
