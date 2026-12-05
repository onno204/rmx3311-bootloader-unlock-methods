# Downgrade: EU Android 15 (1650) → EU Android 12 service ROM (A.13)

Purpose of the downgrade: the Deep Testing program's gates are
build-dependent, and the community unlock chains start from older builds. The
A.13 package is Realme's **official service-restore package for locked
phones**, which matters: it is the one firmware class the bootloader is
expected to accept.

## Package

`RMX3311GDPR_11_A.13_2022021322070096.ofp` — Realme service OFP (regional
EU/GDPR variant). OFP is Realme's container: it decrypts to `rawprogram*.xml`
+ partition images + vendor extras. Note the package contains several
NV/super regional combinations (EUEX vs EU-NONEEA-Double); a loose `build.prop`
check is not enough to pick images — use the manifest (`ProFile.xml`).

## AVB rollback analysis (was the big open risk)

Realme encodes security-patch dates as AVB chain **rollback indexes**. Parsed
from the two builds' vbmeta images:

| chain | 1650 declares | A.13 declares |
|---|---|---|
| loc1 vendor_boot | 1 | (same layout) |
| loc2 vbmeta_system | 2026-01-01 | 2021-12-05 |
| loc3 dtbo | 0 | 0 |
| loc4 boot | 0 | 0 |
| loc5 vbmeta_vendor | 2026-01-01 | 2021-12-05 |

Under strict AVB semantics the A.13 `vbmeta_system`/`vbmeta_vendor` fail
anti-rollback (2021 < 2026) and the device should refuse to boot. In practice
**it boots anyway** — consistent with the package being the service-restore
path. Do not generalize this to arbitrary downgrades; it was a reasoned risk
with a guaranteed undo (the EDL backup always passes its own stored values).

## Flash selection policy (OplusEdlTool)

Load the OFP's `rawprogram` set, then **skip**:

| Skip | Why |
|---|---|
| `persist` | calibration — device-unique |
| `ocdt` | display calibration — device-unique |
| `secdata` | provisioning |
| `userdata` | keeps the undo data-preserving; a successful first boot wipes it anyway |
| `modemst1`, `modemst2`, `fsg`, `fsc` | EFS / IMEI / radio calibration (the OFP rows for these have empty filenames anyway — unflashable by construction) |
| `oplusdycnvbk`, `oplusstanvbk_a/b`, `oplusreserve1/2`, `DRIVER` (LUN5 group) | device-unique NV |

Flash everything else: full boot chain (`xbl`, `abl`, `boot`, `vendor_boot`,
`dtbo`), the vbmeta set, `super` (system/vendor/odm/my_*), `metadata`,
`NON-HLOS.bin` (modem firmware), `keymaster`, etc. Rows showing
"Double-Click to select file" with an empty filename are simply absent from
the package — leave them unmapped.

UI: click **Load** first (populate rows), select per above, then the green
**Write Selected**. Expect segmented-super handling and several minutes.

## Result on this device (2026-12-03)

- Boots Android 12, security patch 2021-12-05, model `RMX3311`.
- Both IMEIs present, 4G and WiFi functional.
- ADB serial unchanged; OEM unlocking + USB debugging re-enabled fine.
- One recovery-screen bootloop on first attempt (`fs_mgr_mount_all` /
  data wipe needed) — resolved with the standard data wipe.

## After the downgrade

The Deep Testing app (see docs/05) installs on A.13 (the app-signature
blacklist of the Android 15 build is absent there), but the server rejects
the *EU model* outright. That finding is what drove the CN cross-flash in
docs/04.
