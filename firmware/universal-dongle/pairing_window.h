// SPDX-License-Identifier: MIT
#pragma once

#include <cstdint>

// Caller serializes access. A window authorizes only one in-flight pairing;
// reconnecting an existing bond is independent of enrollment.
class PairingWindow {
public:
    static constexpr int64_t duration_ms = 60'000;

    void open(int64_t now) {
        deadline_ = now + duration_ms;
    }

    int64_t remaining(int64_t now) const {
        return deadline_ > now ? deadline_ - now : 0;
    }

    bool active(int64_t now) const {
        return remaining(now) != 0;
    }

    bool discover_new(int64_t now) const {
        return active(now) && candidate_ == -1;
    }

    bool connect(int64_t now, int index, bool bonded) {
        return bonded || (active(now) && claim(index));
    }

    bool authorize(int64_t now, int index) {
        // An already-authorized SMP exchange may finish after the deadline.
        if (candidate_ == index && authorized_) {
            return true;
        }
        if (!active(now) || !claim(index)) {
            return false;
        }
        authorized_ = true;
        return true;
    }

    bool complete(int index, bool bonded) {
        if (candidate_ != index || !authorized_) {
            return false;
        }
        release(index);
        if (bonded) {
            deadline_ = 0;
            return true;
        }
        return false;
    }

    // Address resolution can finish during link encryption. Do not mistake
    // a late-recognized existing bond for the newly enrolled candidate.
    void recognize_existing(int index) {
        if (candidate_ == index && !authorized_) {
            release(index);
        }
    }

    void release(int index) {
        if (candidate_ == index) {
            candidate_ = -1;
            authorized_ = false;
        }
    }

    void close() {
        deadline_ = 0;
        candidate_ = -1;
        authorized_ = false;
    }

private:
    bool claim(int index) {
        if (candidate_ != -1 && candidate_ != index) {
            return false;
        }
        candidate_ = index;
        return true;
    }

    int64_t deadline_ = 0;
    int candidate_ = -1;
    bool authorized_ = false;
};
