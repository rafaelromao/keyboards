#include "pairing_window.h"
#include <cassert>

int main() {
    PairingWindow window;

    // Cold boot does not authorize even the first unknown device.
    assert(!window.active(0));
    assert(window.connect(0, 0, true));
    assert(!window.connect(0, 1, false));
    assert(!window.authorize(0, 1));

    // Reset (or explicit WebHID) opens exactly 60 seconds.
    window.open(100);
    assert(window.discover_new(100));
    assert(window.remaining(100) == 60'000);
    assert(window.connect(200, 0, true));
    assert(window.discover_new(200));  // a known reconnect never consumes it
    assert(!window.complete(0, true));
    assert(window.discover_new(200));
    assert(window.connect(201, 5, false));
    window.recognize_existing(5);
    assert(window.discover_new(202));

    // One candidate at a time. Existing bonds may still reconnect.
    assert(window.connect(300, 1, false));
    assert(!window.discover_new(300));
    assert(!window.connect(301, 2, false));
    assert(window.connect(301, 0, true));
    assert(!window.authorize(301, 2));
    assert(window.authorize(302, 1));
    window.recognize_existing(1);
    assert(!window.discover_new(303));

    // Pairing failure/disconnect releases the candidate without closing early.
    window.release(1);
    assert(window.discover_new(400));
    assert(window.connect(400, 2, false));
    assert(window.authorize(400, 2));
    assert(window.complete(2, true));
    assert(!window.active(401));
    assert(!window.connect(401, 3, false));
    assert(window.connect(401, 2, true));

    // Idle timeout; a connection which never initiated SMP is not authorized.
    window.open(1000);
    assert(window.active(60'999));
    assert(window.connect(60'999, 3, false));
    assert(!window.active(61'000));
    assert(!window.authorize(61'000, 3));
    window.release(3);

    // SMP explicitly authorized within the window may finish after expiry.
    window.open(70'000);
    assert(window.connect(129'999, 3, false));
    assert(window.authorize(129'999, 3));
    assert(!window.discover_new(130'000));
    assert(!window.connect(130'000, 4, false));
    assert(window.complete(3, true));

    // Clearing bonds also closes enrollment.
    window.open(140'000);
    assert(window.connect(140'100, 4, false));
    window.close();
    assert(!window.authorize(140'200, 4));

    // A renewed explicit request is the only way to open a fresh window.
    window.open(150'000);
    assert(window.active(150'000));
    window.open(200'000);
    assert(window.active(210'000));
    assert(!window.active(260'000));
}
