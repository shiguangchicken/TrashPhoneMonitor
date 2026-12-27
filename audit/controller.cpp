// Runs the delivered setup()/loop() against simulated pins, time and SPP input.
// A nonzero exit indicates a release finding. No attached hardware is used.
#include <cstdio>
#include <cassert>
#include "../firmware/src/main.cpp"
int failures=0;
void check(bool ok,const char* test){
    printf("%s %s\n",ok?"PASS":"FAIL",test);
    failures+=!ok;
}
void tick(char c=0){
    if(c)btPort.queue.push_back(c);
    loop();
    assert(level[27] || level[23]);
}
bool stopped(){ return level[27] && level[23]; }
int main(){
    setup();check(stopped(),"disabled_on_boot");
    level[PAIR_N]=LOW;btPort.request(123456);tick();
    check(btPort.reply!=1,"no_auto_pair_if_button_already_held");
    level[PAIR_N]=HIGH;btPort.reply=-1;btPort.request(123456);
    delay(15001);level[PAIR_N]=LOW;tick();
    check(btPort.reply!=1,"pair_reject_after_deadline_if_loop_delayed");
    level[PAIR_N]=HIGH; level[ARM_N]=LOW; tick('U');
    check(stopped(),"direction_blocked_before_stop");
    tick('S');uint64_t start=us;
    // 100 turns of 16000 pulses, including a micros() wrap.
    us=uint64_t(UINT32_MAX)-50000;tick();tick('S');start=us;
    for(int i=0;i<3200001;i++)tick(i%80==0?'U':0);
    printf("pitch_steps=%d elapsed_s=%.3f frequency_Hz=%.3f\n",pulses[18],(us-start)/1e6,pulses[18]*1e6/(us-start));
    check(pulses[18]==1600000 && !pulses[25],"ideal_pulse_count_across_micros_wrap");
    for(int i=0;i<1000;i++){
        tick(i%2?'D':'U');tick();tick();
        assert(level[19]==(i%2==0));
    }
    tick('S');check(stopped(),"stop_after_1000_direction_commands");
    tick('L');btPort.online=false;tick();btPort.online=true;tick('L');
    check(stopped(),"no_direction_after_disconnect");
    tick('S');tick('R');delay(299);tick();
    check(stopped(),"silence_timeout_300ms");
    tick('S');tick('R');delay(350);tick('R');
    check(stopped(),"timeout_before_accepting_late_direction_after_loop_stall");
    tick('S');tick('U');tick('?');tick('U');
    check(stopped(),"invalid_frame_requires_fresh_stop");
    tick('S');tick('D');level[ARM_N]=HIGH;tick();
    check(stopped(),"arm_open_disables_outputs");
    // Model the camera's idle S transmissions followed by the same held button.
    level[ARM_N]=LOW;tick('S');tick('U');
    check(stopped(),"require_evidence_of_user_release_after_arm_not_just_idle_S");
    return failures?1:0;
}
