# EDL, Sahara, the OPLUS VIP handshake, backup & restore

The GT2 (SM8350) exposes **Qualcomm Emergency Download mode (EDL)** even with
a locked bootloader. EDL speaks two protocols: **Sahara** (loader upload) and
**Firehose** (raw storage access). OPLUS loaders additionally require a
"VIP" authentication exchange before Firehose commands are accepted. With
that, the entire UFS content can be read and written — which makes EDL both
the escape hatch and the rollback anchor for everything else in this repo.

## Entering EDL

- From Android: `adb reboot edl` (works on the builds tested).
- Physical: holding both volume buttons while connecting USB instead boots
  recovery — do not assume guide button combos; verify by USB identity.
- Verify in Device Manager for `VID_05C6&PID_9008` ("Qualcomm HS-USB
  QDLoader 9008"). A black screen alone is not proof. Windows "Problem code
  28" = missing driver; install the Qualcomm QDLoader driver and confirm it
  binds to the COM port.
- COM port assignments change between sessions — rediscover with
  `Get-PnpDevice -PresentOnly` filtered on `VID_05C6&PID_9008`.
- Exit EDL without flashing: Power + Volume Up (long press) → normal boot.

## Sahara loader upload

The device boots the uploaded programmer (loader), then hands over to
Firehose. Verified on this handset with the OPLUS generic SM8350 trio:

```
OPPO_SM8350_New_Chimera_V2.6.elf     947,952 B   (Sahara image 13)
OPPO_SM8350_New_Chimera_Digest.elf    27,700 B   (MBN v6 image 26, signed digest table)
OPPO_SM8350_New_Chimera_Sign.bin       4,096 B   (signature block)
```

Sahara exchange observed (all statuses success):

```
END_TRANSFER image=13 status=0 transferred=943912
DONE_RESPONSE status=1                 (complete)
loader banner: SM8350_V2.6 ...         (loader executing)
```

Only two public programmers are accepted by this device family (Secure Boot
pins the loader signature) — do not expect to swap in arbitrary loaders.

## The VIP (signed-digest) Firehose handshake

A bare Firehose `<nop/>` gets:

```
VIP is enabled, receiving the partition info of size 38912
ERROR: Verifying signature failed with 3
ERROR: Authentication of signed hash failed 0
<response value="NAK">
```

The correct exchange (as also implemented by OplusEdlTool and documented in
bkerler/edl PR #829) is three stages:

1. **Raw** digest container (`Digest.elf`) → response contains
   `ERROR: 161, 132` **and** `<response value="ACK"/>`. The error line is the
   digest-table header echo (161 records × 132 bytes) and is **non-fatal**.
2. `<verify value="ping" EnableVip="1"/>` → ACK with `rawmode="true"`.
3. **Raw** `Sign.bin` → `INFO: verify passed.` ← the only authoritative
   success marker.

After `verify passed.` ordinary Firehose commands work. Any NAK or
VIP-signature error in a stage means stop — do not "try the next file".

## Backup (the rollback anchor)

With the handshake complete, OplusEdlTool's read path dumps every partition.
Full backup of the original build `1650` on this device:

- **113 `.img` files + exported `rawprogram0-5.xml`, 14.82 GB**, ~30–60 min.
- Covers every partition any later step touches: `persist`, `ocdt`,
  `modemst1/2`, `fsg`, `fsc`, `keystore`, `devinfo`, `ssd`, both vbmeta sets,
  the full boot chain, `super` (system/vendor/odm/my_*).
- `userdata` is excluded by the tool's read exclusion list (undocumented but
  consistent); a device-unique-data backup is therefore OS-only. Acceptable:
  a restore forces a data wipe anyway.
- Keep two copies of the backup.

**Do this before any other step.** Everything downstream is recoverable from
it: a bad flash is fixed by writing known-good images again.

## Restore

1. `adb reboot edl`, run OplusEdlTool → **Flash Package** → **Load** → select
   the exported `rawprogram0-5.xml` from the backup directory. Rows map to the
   `.img` files automatically.
2. **Selection policy for a restore: write EVERYTHING the backup contains** —
   Protect LUN5 **OFF**, all rows selected, nothing left unmapped
   ("Double-Click to select file" = row not written!). This includes
   `modemst1/2`, `fsg`, `fsc` (note: on this device the modem EFS lives
   **inside LUN5**), the LUN5 NV members (`oplusstanvbk`, `oplusdycnvbk`,
   `oplusreserve`, `DRIVER`), `persist`, `ocdt`, `secdata`.
   - A restore writes your device's **own** bytes back — every one of these
     partitions is device-unique but restoring its own backup is
     non-destructive. **User data is never touched**: `userdata` is excluded
     from backups and is the only thing that can trigger a wipe.
   - The skip-list discipline (protect LUN5 / unique data) applies to
     flashing **foreign firmware** (OFP/OTA images), NOT to restoring your
     own backup.
3. **Lesson learned the hard way (2026-12-05):** a *partial* restore (skipped
   rows + LUN5 protected) produced a healthy-looking boot with a broken modem
   stack: `SET_PREFERRED_DATA_MODEM → INTERNAL_ERR (error 38)` looping every
   5 s in `PhoneSwitcher`, `SST: malformed RIL response … NullPointerException
   … CellIdentity`, `mVoiceRegState=POWER_OFF`, no bars on either SIM slot,
   airplane-mode toggles ineffective. EFS-only re-restore did **not** fix it.
   the complete write did. If you ever see that symptom cluster, re-run the
   restore with every row selected before debugging anything else.
4. Green **Write Selected**. ~15 GB, 10–20 min. Do not touch the cable.
5. First boot after restoring over a foreign state lands in recovery with
   **`boot reason: init_user0_failed`** — the old userdata's encryption
   metadata doesn't match the restored OS. Fix: **Format data** in recovery
   (it may ask for the *current* lock-screen PIN or show a confirmation
   code), then reboot. First boot takes a few minutes.
5. Verify: `getprop ro.product.model` = `RMX3311`,
   `getprop ro.build.display.id` contains `1650`, `*#06#` shows both IMEIs.

Restoring a backup made at a *different* moment (e.g. the later CN `C.05`
backup) is the identical procedure with that directory.

## Safety notes learned the hard way

- OplusEdlTool's "Excluded N partitions for Read" message means the tool's
  exclusion list — not an error.
- The tool's UFS **FFU (firmware update)** config exists in service packages
  but the tool never sends `firmwarewrite`; only vendor MSM tooling would
  touch storage firmware.
- v2/v3 helper EXEs ship without embedded Authenticode signatures — verify
  hashes yourself; that's a provenance gap, not proof of tampering.
- `SendDigestsAsync`-style helpers don't always check process exit codes —
  a green UI is not authentication proof. The protocol marker is
  `verify passed.`
