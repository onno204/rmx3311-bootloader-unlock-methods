# Artifacts

Everything the chain needs, with provenance and hashes. Small redistributable
files live in this directory; multi-GB firmware is **linked + hashed only**
(GitHub is not a firmware mirror). Verify every file against
[`SHA256SUMS`](SHA256SUMS) before use.

> Redistributed third-party binaries remain the property of their vendors.
> They are provided here purely as research references; if you prefer, fetch
> them from the listed sources yourself and compare the hashes.

## Included in this directory

| file | size | sha256 (first 16) | what it is | source |
|---|---|---|---|---|
| `DeepTesting-targa-0516.apk` | 5,484,405 | `170e881ce501f1d6…` | `com.coloros.deeptesting` 1.1.0-era (minSdk 29), the build verified throughout this chain (runs as uid 1000, real signature) | XDA 2026 guide attachment [6348985](https://xdaforums.com/attachments/deeptesting-targa-0516-apk.6348985/) |
| `OPLocalUpdate_For_Android12.apk` | 3,424,088 | `57751a3b0f5f1727…` | local update app (`com.oneplus.opbackup`) for Android-12-era devices — the file-swap vehicle | [frpunlocking-com/OPLocalUpdateAPKs release 12-15](https://github.com/frpunlocking-com/OPLocalUpdateAPKs/releases/tag/12-15) |
| `decoy/` (4 files) | 4,444 | see SHA256SUMS | the unpatched "fake rollback" decoy package, extracted from `RMX3312_assistant_in.zip` — metadata-only, no payload | XDA 2026 guide attachment [6348983](https://xdaforums.com/attachments/rmx3312_assistant_in-zip.6348983/) |
| `ota-patched-RMX3311.zip` | 4,517 | `450a79b9af3b7170…` | the decoy patched for RMX3311/project 216B3 (output of `scripts/patch_decoy_metadata.py` applied to `decoy/`) | generated — reproducible with the script |

Re-zip the decoy yourself if you prefer not to use the pre-patched one:

```
python scripts/patch_decoy_metadata.py artifacts/decoy ota.zip
```

## Linked only (fetch + verify yourself)

| file | size | sha256 | what it is | official source |
|---|---|---|---|---|
| `DeepTesting-encrypt-realme-09051708.apk` | 9,920,617 | `f027dd889dc18a6023e97090aa23a342f4acd989cc52a32acbef6d56a26d233f` | **Deep Testing v1.1.1 (versionCode 12, minSdk 33)** — the *current official* app build | **Official Realme CDN**: `https://rms11.realme.net/SW/APK/DeepTesting-encrypt-realme-09051708.apk` (linked from Realme's official BL-unlock guide, oppo.cn thread 402874650). Prefer this one for the arming step; the included 1.1.0-era build works too |
| `platform-tools.zip` | — | — | official fastboot/adb for Windows | **Official**: `https://rms11.realme.net/SW/Tools/platform-tools.zip` |
| `RMX3311GDPR_11_A.13_2022021322070096.ofp` | 10,638,823,424 | `956d7bb514aeb465a8166f4a3ed3bad4edea6035dc51a2854f5b0aa6cec440d7` | EU/GDPR Android 12 **service ROM** (OFP) for RMX3311 — the downgrade package | Realme service-release firmware. Mirrors vary (Realme support portals / community mirrors); no stable official CDN URL. **Verify the hash** — a tampered service ROM is the worst-case file in this whole project |
| `RMX3310_11_A_OTA_0200_all_0265bb_CN.zip` | 5,572,056,991 | `f74f8f38eea2ffc9bbbf4c0843a1ed39af252e7a4a880fe82fc890149f348502` | CN full OTA (Android 12, `A.20`) for RMX3310 — the cross-flash payload | **Official Realme CDN**: `https://rbp01.realme.net/GT_2/RMX3310_11_A_OTA_0200_all_0265bb_CN.zip` |
| `heytap_usercenter.apk` (v10.1.2) | 54,536,299 | `2722e8210d490e8817dfbf580dae3e287627d6eba4148bb4250791e8cfc75d3c` | HeyTap account app (needed on EU builds; built into CN builds) | APKMirror (`com.heytap.usercenter`); officially delivered by the HeyTap/Realme app store |
| `OPLocalUpdate.apk` (Android-14 build) | 13,908,210 | `86cef04b61702c50432a7c29126562a67f299eb9de91f7d5d106319c0c411701` | the guide's original local-update build (`com.oplus.otaui`) — **wrong era for Android 12**, kept for reference | Google Drive link in the XDA 2026 guide |
| `PixelOS_porsche-17.0-*.zip` | — | published per release | the target ROM | **Official**: `https://download.pixelos.net/seventeen/porsche/` |
| `OPLocalUpdate` toolchain / `OplusEdlTool` | — | — | EDL backup/flash tool (v2 source + v3 GUI) | [github.com/salokrwhite/OplusEdlTool](https://github.com/salokrwhite/OplusEdlTool) — helper EXEs lack embedded Authenticode signatures; verify before use |

## Firmware later in the chain

The CN build that passes the Deep Testing gate (`RMX3310_11.C.05`) arrives as
a **stock OTA**: after the cross-flash, use Settings → About device →
Software update and install the offered update. No separate download needed.

## Not included, on purpose

- Full EDL backups of a real device (private device data, 15 GB).
- Any token/credential caches (`auth.json` etc.).
- The 2023 Perl scripts — obtain from
  [turistu/rmx3474-rooting](https://github.com/turistu/rmx3474-rooting)
  (GPL-3.0) and read its warnings; the v1 API they target is a zombie.
