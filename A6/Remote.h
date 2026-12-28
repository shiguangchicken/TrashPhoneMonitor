#pragma once
#include <stdint.h>

namespace a6 {
// Logical dry contacts only. Never drive a remote PCB directly.
class Remote {
public:
    enum Contact { Open, Left, Right, Up, Down };
    enum { Idle = -1, Backlog = -2 };

    Contact tick(uint32_t now, bool permitted, bool connected, int input) {
        if (!permitted || !connected || (armed && now - last >= 240))
            return reset();
        if (input == Idle) return output;
        if (input == 'S') {
            reset();
            armed = true;
        } else if (!armed) {
            return Open;
        } else if (output == Open) {
            switch (input) {
                case 'L': output = Left;  repeat = 'l'; break;
                case 'R': output = Right; repeat = 'r'; break;
                case 'U': output = Up;    repeat = 'u'; break;
                case 'D': output = Down;  repeat = 'd'; break;
                default: return reset();
            }
        } else if (input != repeat) {
            return reset();
        }
        last = now;
        return output;
    }

private:
    Contact reset() {
        armed = false;
        output = Open;
        return Open;
    }
    bool armed = false;
    uint32_t last = 0;
    Contact output = Open;
    int repeat = 0;
};
}
