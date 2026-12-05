# Deep Testing: the app, the accounts, the gates, the quota

Realme's official bootloader-unlock vehicle is the **Deep Testing** program,
delivered by `com.coloros.deeptesting` with server-side approval. For the GT2
family the supported identity is the **Chinese RMX3310** — hence the
cross-flash in docs/04.

## The app

- Working build: `DeepTesting-targa-0516.apk` (the one in the XDA 2026
  guide). Package `com.coloros.deeptesting`.
- It is *not* preinstalled on CN `A.20`/`C.05` (only `com.oplus.deepthinker`
  is). Install via `adb install`.
- Wrong-signed builds (e.g. APKMirror re-signs) fail with
  `INSTALL_FAILED_SHARED_USER_INCOMPATIBLE: oplus named app is not match
  signature`.
- The app runs as **uid 1000 (`android.uid.system`)** — that's why it can read
  `/proc/oplusVersion/serialID` and why it cannot be patched and reinstalled
  by anyone without the platform key.

UI flow: *Deep testing* splash → **Start application** → warning/agreement →
submit form → **Query verification status**.

## Client-side strings (from the APK's resources)

| string id | text | when |
|---|---|---|
| `107443` | "This device model does not support deep testing." | model/version gate |
| `107444` | "The number of users applying for deep testing has reached the maximum limit." | quota |
| — | "User quota for deep testing has been used up" | quota |

Stated conditions: model on market > 3 months, quota not exhausted, not a
corporate/carrier device.

## What actually gates what (verified on-device)

| State | Server answer |
|---|---|
| EU `RMX3311EEA`, Android 12 A.13 | "This device model does not support deep testing" |
| CN `RMX3310` build `A.20` (Android 12) | same model error |
| CN `RMX3310` build `C.05` (Android 13) | **model gate passes** → `-1004` quota full |
| any model via the dead v1 API | `-1002 该机型不支持申请` (all identities) |

So the gate is **model + build version**, not the ROM region alone. Chinese
sources (ROM乐园, 2026) say Realme accepts only registered/factory builds; the
2026 India GT2 guide OTAs the CN ROM up the ladder before submitting. The
safest recipe: try the submit after **every** OTA rung — `C.05` is the rung
that worked here.

## Accounts

- A HeyTap account is required and the app checks the sign-in state
  ("Error in member sign-in status" when wrong).
- Registration walls by region: a **CN region** account demands a +86 phone
  number; an **India region** account accepts plain e-mail registration.
  That's the documented workaround.
- The account token the app sends is `AccountAgent.getToken(ctx, "3000")` —
  a business token scoped to the app (see docs/06).

## Quota (the current blocker)

Official rules (Realme's own BL-unlock guide, oppo.cn thread 402874650):

- GT series: **300 slots** in the first month after a launch, then **200 slots
  released on the 1st of each month** until maintenance ends. If full:
  *"please try again next month"*.
- **One Realme account may apply for only one device per 60 days** — repeated
  applications answer "duplicate application". (Fine for a single-device
  retry loop: only one *successful* application is ever created.)
- **Unlock codes expire after 7 days** — do the arming within a week of
  approval or re-apply.
- Battery ≥ 60% and OEM unlocking enabled (developer options) before the
  unlock run.
- Server answers seen: `-1004` *"申请不成功，解锁申请数额已满"* (quota full),
  `-1019` *"不存在申请记录"* (no application record — pre-submit state),
  `-1006` *"已成功提交审核，正在审核"* (under review).
- The approval is reportedly valid about **one week** ("default deep testing
  time is one week") — once approved, arm the unlock promptly.

## After approval

1. Boot a ROM the app accepts (the CN `C.05` state; keep an EDL backup of it).
2. Open the app → **Query verification status** shows approved →
   **Start deep testing**.
3. The **app itself reboots the phone into fastboot**.
4. From the PC: `fastboot flashing unlock` (confirm on the device with the
   volume keys). Data wipe follows; the bootloader is then unlocked.
5. Do **not** relock on anything but fully stock firmware.

The fastboot step is bootloader-side and ROM-independent; the *arming* step
must happen in the app on an accepted build.

## Automation

Because the request layer is fully understood (docs/06), the application can
be retried unattended: a small client keeps the account tokens fresh and
calls `apply-unlock` several times a day, staying silent while the answer is
the known "quota full" and alerting on any state change. See
[`scripts/`](../scripts/).
