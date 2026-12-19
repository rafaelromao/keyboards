# Host OS detection through the Universal Dongle

Checked 2026-12-18 against first-party source (pinned revisions below). Nothing
was built or flashed for this note: every claim is from reading source, and
claims that could not be checked say so. The plan at the end needs approval
before any firmware changes.

## The problem

A keyboard such as the Rommana connects over Bluetooth to the
[Universal Dongle](https://github.com/rafaelromao/universal-dongle), which is
plugged into a monitor behind a USB switch that selects a Linux PC or a Mac.
`zmk-os-detection` runs on the keyboard and fingerprints its Bluetooth host.
That host is the dongle, which looks the same whichever computer is selected, so
the keyboard cannot tell Linux from macOS. The dongle's README already lists
"host OS detection" among the things that are "not guaranteed to be forwarded".

Detection from the keyboard to a directly connected computer is unaffected: a
`rommana_central_left` build compiles the `os_detection` node, USB and BLE
detection and the GATT read observer (checked in a container build of `main`).

The only place the real host is visible is the dongle's USB side. The work is
therefore three parts: **observe** the host on the dongle, **carry** the verdict
to each keyboard, **consume** it in the keyboard.

## Findings

### A. The dongle can observe the host's enumeration: moderate

- The dongle is a patched [hid-remapper](https://github.com/jfedor2/hid-remapper)
  pinned at tag `r2026-11-26` (`ccc5e06f`, `firmware/upstream.env`), built with
  NCS v3.4.2. Its USB device stack is Zephyr's **new** stack,
  `CONFIG_USB_DEVICE_STACK_NEXT=y` ([prj.conf:60-61][hr-prj]). It is not the
  legacy stack and not TinyUSB.
- `zmk-os-detection`'s USB path hooks `usb_handle_bos`, which exists only in the
  legacy stack ([os_detection_usb.c](../modules/rafaelromao/zmk-os-detection/src/os_detection_usb.c),
  its README says USB detection needs Zephyr's legacy USB stack).
  **That hook does not transfer.**
  The classifier that decides Linux or macOS from request shapes,
  `os_detection_internal.h`, is free of Zephyr headers and can be reused.
- String-descriptor requests are handled by the static `sreq_get_desc_str`,
  reached through `usbd_get_descriptor`, a non-static function whose only caller
  is that handler ([usbd_desc.c:83][z-desc], [usbd_ch9.c:630-638][z-ch9]). The
  host's `wLength` is already parsed into `ch9_data.setup` in a public header
  ([usbd.h:210-293][z-usbd]). **Inferred:** a `-Wl,--wrap=usbd_get_descriptor`
  hook can read `wLength` and count 2-byte probes against 255-byte reads exactly
  as the ZMK module does. Not verified: that it links, or that macOS and Linux
  behave the same against this stack.
- A new upstream host forces a bus reset and a fresh enumeration. The firmware's
  `usbd_msg_cb` handles only `VBUS_READY` and `VBUS_REMOVED` and ignores reset,
  suspend and resume ([main.cc:1007-1020][hr-main]); a patch extends that one
  callback. Which event the user's monitor switch produces (5 V dropped, or only
  the data lines re-routed) is **not known**. The callback runs on the system
  workqueue and can race the USB thread, so a time gap like the ZMK module's
  `USB_STALE_MS` is safer than resetting counters in it.
- Patch plumbing is single-patch: `build.sh` applies one hard-coded patch with
  `git apply`; CI's artifact list and `firmware/test_package.py` name it. A second
  patch means looping over patches in `build.sh`, the CI list and the test, or
  extending patch 0001.
- Upstream is MIT with the notice kept in `firmware/LICENSE.hid-remapper`;
  Zephyr sources are Apache-2.0.

### B. The dongle does not forward anything to keyboards today

- The nRF build receives the host's keyboard-LED report but its output sink is an
  empty stub: `queue_out_report` is `// TODO` ([main.cc:1183-1185][hr-main]), as
  are the feature-report functions. No code in the tree writes to a keyboard.
  The Pico W build does forward ([main_bt.cc:943-950][hr-bt]); the nRF gap is
  unfinished upstream work. The dongle README's non-forwarding statement is
  therefore accurate, not an untested claim.
- The writing primitive exists: `bt_hogp_rep_write_wo_rsp`
  ([hogp.c:1239-1272][ncs-hogp]), one write in flight per report (`-EBUSY`).
  hid-remapper rediscovers GATT on every connect and keeps no cache
  ([main.cc:641-645][hr-main]), so a write after each connect is possible, and
  zero is never sent unprompted because the engine only sends changes from a
  zeroed baseline ([remapper.cc:1519][hr-remapper]).
- **Side effect worth knowing:** your keymap's vim mode is driven by host-written
  keyboard LEDs (below). With this sink a stub, LED-based features such as that
  one do not reach keyboards through the dongle either. Not hardware-tested.

### C. The keyboard can consume a signal; the LED bits are not free

- `CONFIG_ZMK_HID_INDICATORS` is already on in the Rommana build. A BLE write to
  the LED output report reaches ZMK per profile
  ([hog.c:122-146][zmk-hog], [hid_indicators.c:19-68][zmk-ind]) and raises
  `zmk_hid_indicators_changed`, which carries only the **selected** profile's
  byte, so a listener must poll every profile.
- **The obvious channel is taken.** `zmk/features/vim.dtsi:29-44` declares
  `vim_sync` (`zmk,hid-indicator-code-listener`) over Compose, Kana and Scroll
  Lock as a 3-bit code, with codes 1-7 all assigned. Num and Caps are left to the
  OS. An OS flag on Compose or Kana would be decoded as a vim mode. Separately,
  Linux sends the whole LED report on any LED change
  ([hid-input.c:1799-1845][lnx-hid]), and `vim.dtsi` documents that Linux
  compositors write all five indicators without ever setting those three. macOS
  behaviour is not verified.
- `zmk-os-detection` keeps one verdict per BLE profile and settles the
  fingerprint about 1 s after discovery. The dongle itself fingerprints as some
  OS, so a signal would be overwritten by it unless the module holds two slots
  (`effective = signal ?: fingerprint`). Nothing clears BLE verdicts on
  disconnect today (USB does). A cached-GATT reconnect sends no fingerprint, so
  there the signal is the only source. `apply()` already ignores UNKNOWN and an
  unchanged layer, so a manual toggle keeps winning.
- Prior art: cormoran's detector fingerprints a direct host only; QMK syncs a
  detected OS between split halves, not across a host hop. No established
  convention for carrying an OS flag over LED bits or a vendor channel was found
  (only HID Remapper was searched for this).

### Conflict between the sub-reports

Research B recommended LED bits (Compose = macOS, Kana = "OS known"). Research C
found the `vim_sync` collision. I checked `zmk/features/vim.dtsi` and
the compiled Rommana configuration myself (`CONFIG_ZMK_HID_INDICATORS=y` and
the code listener are on) and C is right. The recommendation below uses a
dedicated GATT characteristic instead.

## Channel options

| | LED bits | Vendor GATT characteristic (recommended) | Vendor HID report |
| --- | --- | --- | --- |
| Collides with `vim_sync` / real hosts | **Yes** | No: only the dongle writes it | No |
| Dongle work | Implement the sink | Sink-like write plus a third discovery step | Implement the sink |
| Keyboard work | Listener | New small service in `zmk-os-detection` | Edit ZMK's fixed report map |
| Hosts with cached report map (inferred, not tested) | Unchanged | GATT database hash changes once | May need re-pair |
| A plain computer can fake it | Yes, by setting LEDs | No: absence means "plain host" | No |

## Plan (for approval; nothing started)

Order matters: the keyboard side is a no-op without a sender, so it can land
first and be proven in isolation.

0. **Spike on hardware (blocks the rest).** Build the dongle with a logging-only
   patch: count string requests by `wLength` and print each USB reset/VBUS event.
   Plug it into the Mac and the Linux PC, then switch through the monitor.
   Answers: does the fingerprint match the ZMK module's table on this stack, and
   what does the switch do on the bus.
1. **Keyboard side, `zmk-os-detection`.** Vendor GATT service with one 1-byte
   encrypted-write characteristic; `ZMK_OS_DETECTION_BLE_SIGNAL` (depends on BLE);
   a per-profile signal slot with precedence over the fingerprint, cleared on
   disconnect or re-pair; `zmk_os_detection_report_signal(profile, os)`. Host-side
   tests with the existing fakes: signal wins over the dongle's own fingerprint,
   a missing signal leaves the fingerprint path untouched, a disconnect clears it.
2. **Dongle observer, universal-dongle patch 0002.** `--wrap` hook, the shared
   classifier, a time-gap reset, extended `usbd_msg_cb`; `build.sh`, CI and
   `test_package.py` updated for two patches. Verified from the stage-0 logs.
3. **Dongle writer.** On each keyboard connect and on every OS change, discover
   the vendor characteristic (third step in the discovery chain) and write the
   verdict; handle `-EBUSY` and retry.
4. **Integration on hardware.** Rommana through the dongle and the switch:
   Linux to Mac and back, keyboard reboot, dongle reboot, a second keyboard, and
   a keyboard also paired directly to a PC (the fingerprint path must still work).
5. **Release.** Dongle firmware artifact from CI, pin bump and docs in
   `keyboards`.

Order of pull requests: `zmk-os-detection`, then `universal-dongle`, then
`keyboards`. Size, relative: stage 0 small, 1 medium, 2 medium, 3 medium, 4 small
but needs the hardware, 5 small.

## Decisions

Settled 2026-12-18 by the owner, with one hard requirement: the module must keep
working exactly as before for a directly connected computer **and** work through
the dongle.

1. Channel: a dedicated GATT characteristic, not the LED bits.
2. Also implement LED forwarding in the dongle's sink, so host-written keyboard
   LEDs (including `vim_sync`) reach keyboards through the dongle. It is separate
   from the OS signal and uses a different channel, so the two cannot collide.
3. The owner can flash a logging build of the dongle for stage 0. Output is on
   UART0, so capturing it needs a 3.3 V USB-serial adapter on the dongle's TX pad.
4. Scope is Linux versus macOS only. Windows looks like Linux, as in the module.

### Protocol, version 1

- Service UUID `a559f391-f76f-470c-a6de-210f097cec9e`, characteristic UUID
  `7a6c1df8-25a8-484a-b459-8fde245f5868`; write and write-without-response, no
  read, encrypted link required.
- Value: exactly one byte, the value of the module's `enum zmk_os`: `0` unknown,
  `1` macOS, `2` Linux. Anything else is refused.
- The signal outranks the keyboard's own fingerprint for the profile it arrived
  on and is bound to the peer that wrote it; a profile that never receives one is
  judged exactly as before.

(An earlier draft of this plan, in conversation, had `1` as Linux and `2` as
macOS. Using the enum's own values removes a translation table.)

## Status

| Stage | State |
| --- | --- |
| 1 Keyboard side (`zmk-os-detection`) | [zmk-os-detection#2](https://github.com/rafaelromao/zmk-os-detection/pull/2): host-side tests and firmware builds pass (signal on and off); blind review approved the first head; a fresh round is needed after a README fix. Not merged. Not tried against a real central. |
| 2 Dongle observer (patch 0003) | [universal-dongle#5](https://github.com/rafaelromao/universal-dongle/pull/5): CI green, blind review approved, linked image shows the string-descriptor handler calling `__wrap_usbd_get_descriptor`. Draft, not merged. Numbered 0003 because `main` already has a battery patch as 0002. |
| 0 Hardware spike | The owner has no serial adapter, so the UART capture is replaced by a flash code on the dongle's status LED (patch 0006): macOS 3 flashes, Linux 2, unknown 1 long. Folded into stage 4. |
| 3 Dongle writer (patch 0004), LED forwarding (patch 0005), flash code (patch 0006) | [universal-dongle#6](https://github.com/rafaelromao/universal-dongle/pull/6), stacked on #5: CI green; blind review found a lost-update race in the writer, fixed, second round approved. Draft, not merged. |
| Consumer keys (found during testing; patch 0007) | [universal-dongle#7](https://github.com/rafaelromao/universal-dongle/pull/7), stacked on #6: `C_SLEEP` and other consumer keys were dropped because the dongle's USB descriptor did not declare them. CI green, blind review approved. Draft, not merged. |
| 4 Integration | Firmware for the dongle (from #7) and the Rommana left half (from the detector branch) handed to the owner. Waiting for the hardware result. |
| 5 Release | Not started: merge the detector, then the dongle PRs in order, then bump both submodule pins here. |

Known limitation, unchanged by this work: the dongle's Bluetooth build never
requests USB remote wakeup, so a key on a keyboard behind it cannot wake a
sleeping computer.

## Risks

- The `--wrap` target is an internal Zephyr symbol; a later NCS can break it.
  Untested link and behaviour.
- How the monitor switch resets the bus is unknown and affects the re-detection
  trigger.
- The third discovery step in hid-remapper's BLE code is inferred, not read in
  full, and the patch sits next to upstream code that may change.
- A keyboard that is both directly paired and dongle-paired must keep both paths
  working; the two-slot precedence is where that is decided.

## Not verified

macOS LED and Bluetooth behaviour (no first-party statement found); that the
wrap links and fingerprints correctly on this stack; the monitor switch's
electrical behaviour; hid-remapper's full discovery chain; any real hardware.

## Sources

Pinned: hid-remapper `ccc5e06f` (tag `r2026-11-26`), NCS `v3.4.2` (sdk-zephyr
`9133dab6`), ZMK `9ebbeff0`, Linux `v6.12`.

[hr-prj]: https://github.com/jfedor2/hid-remapper/blob/ccc5e06ff14c9414b3eea2c32b799a0e25717dd3/firmware-bluetooth/prj.conf#L60-L61
[hr-main]: https://github.com/jfedor2/hid-remapper/blob/ccc5e06ff14c9414b3eea2c32b799a0e25717dd3/firmware-bluetooth/src/main.cc
[hr-bt]: https://github.com/jfedor2/hid-remapper/blob/ccc5e06ff14c9414b3eea2c32b799a0e25717dd3/firmware/src/main_bt.cc#L943-L950
[hr-remapper]: https://github.com/jfedor2/hid-remapper/blob/ccc5e06ff14c9414b3eea2c32b799a0e25717dd3/firmware/src/remapper.cc#L1519
[z-desc]: https://github.com/nrfconnect/sdk-zephyr/blob/9133dab6b066f9d43a04aa6f645473f499d97522/subsys/usb/device_next/usbd_desc.c#L83
[z-ch9]: https://github.com/nrfconnect/sdk-zephyr/blob/9133dab6b066f9d43a04aa6f645473f499d97522/subsys/usb/device_next/usbd_ch9.c#L630-L638
[z-usbd]: https://github.com/nrfconnect/sdk-zephyr/blob/9133dab6b066f9d43a04aa6f645473f499d97522/include/zephyr/usb/usbd.h#L210-L293
[ncs-hogp]: https://github.com/nrfconnect/sdk-nrf/blob/v3.4.2/subsys/bluetooth/services/hogp.c#L1239-L1272
[zmk-hog]: https://github.com/zmkfirmware/zmk/blob/9ebbeff0a8b69a42f14aec022cdf16c7a107b9e0/app/src/hog.c#L122-L146
[zmk-ind]: https://github.com/zmkfirmware/zmk/blob/9ebbeff0a8b69a42f14aec022cdf16c7a107b9e0/app/src/hid_indicators.c#L19-L68
[lnx-hid]: https://github.com/torvalds/linux/blob/v6.12/drivers/hid/hid-input.c#L1799-L1845
