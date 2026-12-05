# Cross-flash to Chinese firmware: the OPLocalUpdate file-swap

Realme's local update app validates a package's identity (model, device,
version) at *selection* time, but installs whatever file sits at the path at
*install* time. That gap is the whole trick: present a benign package that
passes validation, swap the file, then confirm.

## Tooling

- **`OPLocalUpdate_For_Android12.apk`** (frpunlocking-com/OPLocalUpdateAPKs)
  — installs as `com.oneplus.opbackup`, launches standalone (not a Settings
  entry):
  ```
  adb install OPLocalUpdate_For_Android12.apk
  adb shell monkey -p com.oneplus.opbackup -c android.intent.category.LAUNCHER 1
  ```
  There is an Android-14 build (`com.oplus.otaui`) — the wrong era for an
  Android 12 target; use the 12 build.
- The stock updater's own "Local install" is **not** usable for this: it
  stages a copy at selection time, so post-selection swaps don't take effect.

## The decoy ("fake rollback" package)

The community decoy (`RMX3312_assistant_in.zip`) is a crafted metadata-only
package: `META-INF/com/android/metadata`, `metadata.pb`,
`payload_properties.txt` — **no payload**. It never installs anything; it
only has to pass selection.

Anatomy of its metadata (why it works):

| field | value | meaning |
|---|---|---|
| `pre-device` | `RE58B2L1` | the hardware device id — **shared by RMX3311EEA and RMX3312**, so it matches the EU phone |
| `security_patch` | `2088-08-05` | far-future date defeats downgrade/rollback guards |
| `product_name` / `ota-id` / `version_name` | `RMX3312…` | model fields — these must match **your** device |

The package carries **no OTA signature** (`otacert` only) and OPLocalUpdate
does not verify signatures — so patching its metadata is safe.

## Patching the decoy for your model

All edits must be **same-length** to keep `metadata.pb` (protobuf,
length-prefixed) valid — and conveniently `RMX3312`→`RMX3311` is 7→7 chars,
`216B2`→`216B3` likewise. Apply to **both** `metadata` and `metadata.pb`:

- `RMX3312` → `RMX3311` (model, ota-id, version_name, post-build)
- `216B2` → `216B3` (the oplus project number)

See [`scripts/patch_decoy_metadata.py`](../scripts/patch_decoy_metadata.py).
Then re-zip the folder as `ota.zip` (stored or deflate, no signature needed).

## The real package

CN full OTA for the RMX3310 (Android 12, `A.20`):

```
https://rbp01.realme.net/GT_2/RMX3310_11_A_OTA_0200_all_0265bb_CN.zip
```

(5.57 GB, `payload.bin` A/B OTA; extract with `payload-dumper-go` if you want
the images for an EDL-based alternative.)

## The dance (exact order matters)

1. `adb push ota.zip /sdcard/ota.zip`
2. Put the real CN package on the phone, e.g. `Documents/ota_target.zip`.
3. Open OPLocalUpdate → select `/ota.zip`.
   It shows *"The package you selected will reset your device to factory
   default…"* — **this popup is the install tap. Do not confirm yet.**
4. **With the popup open**, swap the files from the PC:
   ```powershell
   adb shell rm /sdcard/ota.zip
   adb shell mv /sdcard/Documents/ota_target.zip /sdcard/ota.zip
   ```
5. Tap **Confirm**. The phone wipes and installs the Chinese ROM.
   First boot: several minutes into the setup wizard.

Note the popup asks for the lock-screen credential when confirming — that's
the wipe authorization.

## Result on this device (2026-12-04)

```
ro.product.model     = RMX3310
ro.product.name      = RMX3310
ro.build.version.ota = RMX3310_11.A.20_0200_202208162157
ro.build.display.id  = RMX3310_11_A.20
```

Then one stock-OTA hop brings the build to the Deep-Testing-accepted version:

```
ro.build.version.ota = RMX3310_11.C.05_1050_202211211930   (Android 13)
```

Settings → About device → Software update, repeat until no more updates are
offered *or* you reach `C.05` (the only rung where the Deep Testing model gate
was confirmed to pass — see docs/05; further updating past it was deliberately
not tested).

## Caveats

- The `pre-device` trick relies on `RE58B2L1` being shared across the GT2
  variants. For other devices, patch `pre-device` too (same-length rules
  still apply — if lengths differ, rewrite `metadata.pb` properly).
- If the app rejects the decoy at selection with a model/version error, the
  metadata fields to adjust are `product_name`, `ota-id`, `version_name`,
  `pre-device` and the oplus project number.
- The wiped userdata is expected; keep the EDL backup as the undo.
