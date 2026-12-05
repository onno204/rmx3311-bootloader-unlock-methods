# Sources

Everything consulted or used during the 2026-12-01 → 2026-12-05 research.
Accessed December 2026.

Per-file provenance, sizes and SHA-256 hashes for every artifact (APKs, OFP,
OTAs, decoy package) are in [`artifacts/README.md`](artifacts/README.md).

## Guides & community

- Realme **official** BL unlock guide & Deep Testing program rules (CN, by
  the official "ColorOS升级助手" account) — quota numbers, 7-day unlock-code
  validity, 60-day per-account rule, official APK/platform-tools downloads:
  https://www.oppo.cn/shop/thread-402874650-1
- Official Deep Testing APK (v1.1.1) and platform-tools CDN:
  `https://rms11.realme.net/SW/APK/DeepTesting-encrypt-realme-09051708.apk`
  `https://rms11.realme.net/SW/Tools/platform-tools.zip`
- XDA: *Unlocking Realme GT2 & GT2 Pro bootloader in 2026 (GT8 re-opened)* —
  the India→CN file-swap chain this work is based on:
  https://xdaforums.com/t/guide-unlocking-realme-gt2-gt2-pro-bootloader-in-2026-gt8-re-opened.4823307/
- XDA: *How To Guide: Unlocking using DeepTest (GDPR)* — the 2023 EU unlock
  attempt and its per-build caveats:
  https://xdaforums.com/t/how-to-guide-unlocking-using-deeptest-gdpr.4585829/
- XDA attachment used as the local-update decoy: `RMX3312_assistant_in.zip`
  (a crafted "fake rollback" package, see docs/04-cn-crossflash.md).
- XDA attachment: `DeepTesting-targa-0516.apk` — the Deep Testing app build
  (`com.coloros.deeptesting`) that matches this chain.
- Realme Community (India) — original Deep Testing announcement for the GT2
  family: https://c.realme.com/in/post-details/1591008567903752192
- OnePlus BBS — *Deep Testing announcement & QA (updated 2026-06)* — official
  description of the deep-testing program rules (quotas, review time):
  https://bbs.oneplus.com/thread/1926504022886318086
- Zhihu / ROM乐园 — *Deep Testing for all OnePlus/Realme/OPPO models (2026)* —
  version restrictions, monthly quota (200–300 per model), "apply on the 1st":
  https://www.zhihu.com/tardis/jm/art/2003608363267806697
- XDA thread collating Oppo fastboot-unlock knowledge:
  https://xdaforums.com/t/discussion-a-thread-to-collate-and-share-what-is-known-about-unlocking-fastboot-on-oppo-devices.4490041/

## Tools & code

- turistu/rmx3474-rooting (GPL-3.0) — the 2023 Deep Testing API client
  (`deeptesting-junk.pl`, `oppo.pl`) and the request-schema notes
  (`oppo-deeptesting-1.1.0.diff.md`). `oppo.pl` already speaks the v2
  protocol; issue #20 documents the missing login piece:
  https://github.com/turistu/rmx3474-rooting
- mikoker/deeptest (2026) — complete Python implementation of the current
  DeepTesting + HeyTap UserCenter protocols (email/SMS-OTP login, token
  refresh, all endpoints). Used for the automated applicant:
  https://github.com/mikoker/deeptest
- OplusEdlTool (v2 source + v3 GUI build) — EDL backup/flash tool used for
  the backup, the A.13 downgrade and the restore:
  https://github.com/salokrwhite/OplusEdlTool
  (the v2/v3 helper EXEs ship without embedded Authenticode signatures —
  verify hashes yourself before use)
- bkerler/edl — Sahara/Firehose reference implementation used to decode the
  VIP handshake: https://github.com/bkerler/edl (PR #829 documents OPLUS
  signed-digest handling)
- frpunlocking-com/OPLocalUpdateAPKs — per-Android-version local-update app
  builds (`OPLocalUpdate_For_Android12.apk` installs as `com.oneplus.opbackup`):
  https://github.com/frpunlocking-com/OPLocalUpdateAPKs/releases/tag/12-15
- androguard 4.x — APK/DEX analysis (decompiler `androguard.decompiler.decompile.DvMethod`):
  https://github.com/androguard/androguard
- payload-dumper-go — extracting images from A/B OTA payloads:
  https://github.com/ssut/payload-dumper-go

## Firmware

- EU Android 12 service OFP (GDPR) for RMX3311: `RMX3311GDPR_11_A.13_2022021322070096.ofp`
  (Realme service-release package; used for the downgrade and as the source of
  the partition tables).
- CN full OTA for RMX3310 (Android 12, `A.20`):
  `https://rbp01.realme.net/GT_2/RMX3310_11_A_OTA_0200_all_0265bb_CN.zip`
- CN incremental OTA ladder via the stock updater: `A.20` → `C.05`
  (`RMX3310_11.C.05_1050_202211211930`, Android 13, Nov-2022 build).
- PixelOS 17 `porsche`: https://download.pixelos.net/seventeen/porsche/
- OpenGApps (for ROMs without bundled GMS): https://opengapps.org/

## Hardware / protocol notes

- SM8350 Sahara and Firehose protocol references from the AOSP/vendor
  documentation and the edl client sources (see above).
- OPLUS "VIP" Firehose authentication: raw digest container (`Digest.elf`,
  MBN v6 image26, 27,700 bytes) → `<verify value="ping" EnableVip="1"/>` →
  raw signature (`Sign.bin`, 4,096 bytes) → `verify passed.`
- The Deep Testing app's API v2 request schema is documented in
  docs/06-api-protocol.md, derived from the publicly distributed
  `com.coloros.deeptesting` APK and confirmed against the live server.
