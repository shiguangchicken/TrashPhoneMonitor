#include "Remote.h"
#include <cassert>
#include <cstdio>

using a6::Remote;
int main() {
    const Remote::Contact contacts[] = {Remote::Left, Remote::Right, Remote::Up, Remote::Down};
    for (int i = 0; i < 4; ++i) {
        const int start = "LRUD"[i], repeat = "lrud"[i];
        Remote r;
        auto send = [&](uint32_t t, int c) { return r.tick(t, true, true, c); };
        assert(send(0, start) == Remote::Open);
        assert(send(60, 'S') == Remote::Open);
        assert(send(120, start) == contacts[i]);
        assert(send(180, repeat) == contacts[i]);
        assert(send(419, Remote::Idle) == contacts[i]);
        assert(send(420, Remote::Idle) == Remote::Open);
        assert(send(421, start) == Remote::Open);

        // Every byte and the receive queue fault, each in a fresh session.
        for (int c = Remote::Backlog; c <= 255; ++c) {
            Remote session;
            session.tick(0, true, true, 'S');
            assert(session.tick(60, true, true, start) == contacts[i]);
            bool keep = c == repeat || c == Remote::Idle;
            assert(session.tick(120, true, true, c) == (keep ? contacts[i] : Remote::Open));
            if (!keep)
                assert(session.tick(180, true, true, start) == (c == 'S' ? contacts[i] : Remote::Open));
        }
        for (int fault = 0; fault < 3; ++fault) {
            Remote wrapped;
            wrapped.tick(UINT32_MAX - 119, true, true, 'S');
            assert(wrapped.tick(UINT32_MAX - 59, true, true, start) == contacts[i]);
            assert(wrapped.tick(0, true, true, repeat) == contacts[i]);
            assert(wrapped.tick(fault == 2 ? 240 : 60, fault != 0, fault != 1, repeat) == Remote::Open);
            assert(wrapped.tick(300, true, true, repeat) == Remote::Open);
            assert(wrapped.tick(360, true, true, start) == Remote::Open);
            assert(wrapped.tick(420, true, true, 'S') == Remote::Open);
            assert(wrapped.tick(480, true, true, start) == contacts[i]);
        }
    }
    puts("PASS A6 remote contacts");
}
