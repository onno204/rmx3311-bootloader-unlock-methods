# Endgame: unlock, PixelOS, acceptance tests

Post-quota plan. The unlock itself is 10 minutes; the ROM work is the part
that still needs real-world validation.

## Unlock sequence (once approved)

1. Restore the **CN `RMX3310_11.C.05`** EDL backup (docs/02 restore
   procedure — same skip-lists, Protect LUN5 on, then Format data if it lands
   in recovery).
2. `adb install DeepTesting-targa-0516.apk`, log into the HeyTap account.
3. App → **Query verification status** → approved → **Start deep testing**.
   The app reboots the phone into fastboot automatically.
4. PC:
   ```
   fastboot flashing unlock
   ```
   Confirm on the device with the volume keys. The device wipes.
   (`fastboot devices` needs a working fastboot driver on Windows — the
   unsigned OnePlus driver requires advanced-boot with driver-signature
   enforcement disabled, or use a Linux host.)
5. Verify: `fastboot flashing get_unlock_ability` / the unlock warning
   screen at boot.

**Never** `fastboot flashing lock` on custom firmware — that is a hard brick
route without the original ROM.

## PixelOS install (outline)

Standard A/B-with-recovery flow for `porsche`; exact recovery choice is
community-current at install time:

1. Boot a custom recovery (`fastboot boot <recovery.img>` first, then flash
   `vendor_boot`/`dtbo` per that recovery's instructions).
2. Sideload `PixelOS_porsche-17.0-*.zip`, optionally OpenGApps (MindTheGapps /
   NikGApps) if the build has no bundled GApps.
3. Format data (the unlock wipe + encryption change make this mandatory).
4. First boot → re-verify the acceptance matrix below.

## Acceptance matrix (must all pass before calling this done)

| Test | Notes |
|---|---|
| SIM recognized, 4G/5G + VoLTE | PixelOS `porsche` bundles Indian-era RMX3312 modem firmware — EU band/VoLTE behavior is the #1 unknown |
| DigiD fresh activation + NFC ID-check | requires working device integrity story |
| ING NL app | |
| ABN AMRO NL app | |
| Google Wallet: card provisioning + **real NFC terminal payment** | strictest check; Google treats unlocked bootloaders as a Wallet risk |
| Calls/SMS, GPS, camera, banking notifications | regression sweep |

## Known risks

- **Payments**: Google Wallet may refuse provisioned cards on an unlocked
  bootloader. This is the single biggest acceptance risk of the whole
  project; there is no way to know before trying. Fallbacks: keep the stock
  ROM for payments (secondary SIM/device), or a rooted stock-based setup
  with integrity tooling (its own maintenance treadmill).
- **Modem firmware mismatch** on non-EU builds (see above).
- **AVB/rollback state** after the unlock: flashing anything is now
  bootloader-enforced only in the "verified boot is off" sense; keep the
  original EDL backup until every acceptance test passes.
- Banking apps may regress over time even when they work today.

## If the quota never opens up

Fallbacks already established in the research:

- The file-swap toolchain makes firmware roulette cheap — the CN factory
  (first-release) build is the documented "factory version" variant to try
  next if the model gate reappears at a different rung.
- The API client can submit with **any** model/version string — if the server
  ever accepts another GT2-family identity at the submission endpoint, no
  flashing is needed at all.
- EDL `devinfo` unlock-flag patching (documented to work on *some*
  Realme/OnePlus models) is unverified on the GT2 and was deliberately not
  attempted — a last resort with its own write-up someday.
