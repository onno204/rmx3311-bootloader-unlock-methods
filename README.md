# rmx3311-bootloader-unlock-methods

Realme GT2 RMX3311 (EU-version) bootloader unlock method. (requires Deep Testing)

Research log and working methods for unlocking the bootloader of a **European
Realme GT2 (`RMX3311EEA`)** in order to install a maintained custom ROM
(PixelOS 17 `porsche`), while keeping mobile service, Dutch banking apps
(DigiD / ING / ABN AMRO) and Google Wallet NFC payments as the acceptance
criteria.

All facts below were verified on one real handset between **2026-12-01 and
2026-12-05**. Nothing here is theoretical unless explicitly marked as such.

> [!WARNING]
> Everything described here touches bootloader state, EDL firmware writes and
> server-side unlock applications. It can brick a device, wipe data, or get an
> account banned. No warranty. Read the whole document before acting. Do not
> relock the bootloader on anything but 100% stock firmware.

## TL;DR — the working chain

Realme does not officially support bootloader unlocking for the EU GT2, but
the **Chinese Deep Testing program** does support the GT2 family. The chain:

1. **EDL backup** of the original state (113 partitions, ~15 GB) as the
   rollback anchor.
2. **Official EU Android 12 service ROM (A.13)** flashed over EDL — Realme's
   own locked-phone service package, so the AVB rollback gate does not block.
3. **Cross-flash to Chinese firmware** via the *OPLocalUpdate file-swap*
   trick (a crafted "fake rollback" decoy gets the local updater to install a
   foreign-region full OTA).
4. **OTA to CN build `RMX3310_11.C.05`** (Android 13). This is the build that
   passes the Deep Testing server's model/version gate for `RMX3310`.
5. **Deep Testing application** (`com.coloros.deeptesting`) with a HeyTap
   account → approval → the app reboots the phone into fastboot →
   `fastboot flashing unlock`.
6. Custom recovery + PixelOS.

Steps 1–4 are done and verified. Step 5 is blocked only by Realme's **monthly
quota** (see [docs/05-deep-testing.md](docs/05-deep-testing.md)); the request
layer is fully automated and retries 3×/day.

## Device and starting state

| | |
|---|---|
| Device | Realme GT2, purchased in the Netherlands |
| Model | `RMX3311EEA` (EU) — *not* RMX3312 (IN), *not* RMX3310 (CN), *not* GT2 Pro |
| Codename / board | `porsche` / `RE58B2L1`, project `216B3`, SoC SM8350 |
| Starting ROM | `RMX3311_15.0.0.1650(EX01)`, Android 15 / Realme UI 6, SPL 2026-01-01 |
| Target ROM | PixelOS 17 `porsche` (monthly cadence) |
| Requirements | DigiD, ING NL, ABN AMRO NL, Google Wallet NFC tap-to-pay |

## Timeline

| Date (2026) | Event |
|---|---|
| Dec 1 | Research starts. PixelOS `porsche` chosen over a from-scratch port. Two blockers identified: no unlock path for EU models, and the Android 15 stock updater has install blacklists. |
| Dec 2–3 | EDL chain cracked: Qualcomm 9008 entry, Sahara metadata, programmer upload, and the OPLUS **Chimera VIP handshake** (`verify passed.`). Full EDL backup of build 1650 made (113 images + rawprogram XMLs, 14.82 GB). |
| Dec 3 | **Downgrade to EU Android 12 service ROM A.13** over EDL. Boots; IMEI/radio intact. Deep Testing app installed → server rejects EU model: *"This device model does not support deep testing."* |
| Dec 4 | **Cross-flash to CN firmware** `RMX3310_11.A.20` via the OPLocalUpdate file-swap. Device now reports `RMX3310`. |
| Dec 5 | Stock OTA to **CN `RMX3310_11.C.05`** (Android 13). Deep Testing model gate **passes**; only the monthly quota blocks submission. |
| Dec 5 | Deep Testing API v2 fully reverse-engineered and re-implemented; maintained third-party client (`mikoker/deeptest`) wired up with e-mail-OTP login. Auto-applicant runs 3×/day. |
| Dec 5 | Original build 1650 restored from the EDL backup (`init_user0_failed` on first boot → Format data → clean boot). Phone back to daily-driver state while the application grinds. |

## Status

- Bootloader: **still locked** on the restored EU 1650.
- Unlock application: attempts are answered `-1004` *"unlock application quota
  is full"* — Realme allows ~200–300 approvals per model per month,
  first-come-first-served, resetting around the 1st of the month (00:00
  Beijing time). An automated applicant retries three times a day, with one
  run right after the quota reset.
- On approval: restore the CN `C.05` state (EDL backup), open the app,
  *Start deep testing* → phone reboots to fastboot → `fastboot flashing unlock`.
  The approval appears valid for about one week.

## Repository layout

```
docs/02-edl-sahara-vip.md    EDL entry, Sahara, VIP handshake, backup & restore
docs/03-downgrade-eu-a13.md  A.13 service-ROM downgrade over EDL + AVB analysis
docs/04-cn-crossflash.md     OPLocalUpdate file-swap, decoy anatomy & patching
docs/05-deep-testing.md      app versions, account quirks, error codes, quota
docs/06-api-protocol.md      full API v2 protocol (crypto, headers, schema)
docs/07-endgame-pixelos.md   post-unlock plan and acceptance tests
artifacts/                   the needed APKs/decoy + hashes + official sources
scripts/                     sanitized reference implementations
SOURCES.md                   every source consulted
```

## Negative results (also useful)

- The 2023 `lkf.realmemobile.com/realme/v1/` unlock script is a **zombie**:
  `applyLkUnlock` still answers `-1002` (model unsupported) for every identity,
  while the v2 API at `lk.realmemobile.com/api/v2/` is alive.
- The Deep Testing **app cannot be patched** and re-installed: it runs as
  `android.uid.system` (uid 1000), so a re-signed APK fails with
  `INSTALL_FAILED_SHARED_USER_INCOMPATIBLE`.
- **MITM capture is impossible** on a locked device: the app stack does not
  trust user CAs (no `networkSecurityConfig`), and installing a CA as a system
  CA needs root.
- Cross-region OTA packages are rejected by the stock local updater; only the
  file-swap decoy trick (or EDL) gets foreign firmware onto the device.

## PII note

This repository is intentionally free of personal identifiers: device serial,
IMEIs, account e-mail, tokens and user paths in the scripts are placeholders.
Replace them with your own values.

## License

MIT — see [LICENSE](LICENSE). Third-party tools referenced in
[SOURCES.md](SOURCES.md) remain under their own licenses.
