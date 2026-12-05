# Deep Testing API v2 — protocol reference

Everything the `com.coloros.deeptesting` app says on the wire, recovered from
the public APK and confirmed against the live server (2026-12-05). This
enables unattended application retries.

> Note: the app family has two crypto generations. The **targa-0516** app
> speaks the RSA + AES-CTR scheme below, which the server still accepts. The
> newest app (17.0.3) uses P-256 ECDH + HKDF-SHA256 + AES-256-GCM with a
> `/crypto/cert/upgrade` key rotation — the maintained client
> [`mikoker/deeptest`](https://github.com/mikoker/deeptest) implements that
> one. Both talk to the same endpoints.

## Host and endpoints

Host is chosen by a device feature flag:

```
hasSystemFeature("oppo.version.exp")
    true  -> https://lkf.realmemobile.com/api/v2/     (global / AWS-SG)
    false -> https://lk.realmemobile.com/api/v2/      (CN)
```

Endpoints (paths relative to the base):

| path | purpose |
|---|---|
| `apply-unlock` | submit the unlock application |
| `get-all-status` | application status |
| `check-approve-result` | approval result / unlock code |
| `update-client-lock-status` | post-unlock status report |
| `lock-client` | relock flow |
| `get-history-unlock-code` | historical unlock codes (newer clients) |

Wrong paths return `404`; the right path with a malformed body returns
`200 {"resps":null}`.

## Request

```
POST <base><endpoint>
Content-Type: application/json; charset=utf-8

Headers:
  model          ro.product.name
  otaVersion     ro.build.version.ota
  language       Locale.toLanguageTag()
  key            base64( RSA/ECB/PKCS1Padding( base64(aes_key) ) )
  romVersion     ro.build.display.id
  colorOSVersion ro.build.version.opporom
  androidVersion ro.build.version.release
  trackRegion    ro.oppo.regionmark
  uRegion        persist.sys.oppo.region

Body:
  {"params": "<base64 AES-CTR ciphertext>"}
```

Plaintext JSON inside the cipher (Gson names recovered from `@SerializedName`
annotations):

```json
{
  "chipId": "<contents of /proc/oplusVersion/serialID>",
  "udid": "<IMEI slot 0>",
  "model": "RMX3310",
  "otaVersion": "RMX3310_11.C.05_1050_202211211930",
  "token": "<HeyTap business token, app id 3000>",
  "clientLockStatus": 0,
  "operator": "<ro.oppo.operator>"
}
```

## Crypto (targa-0516 generation)

- One random **AES-256** key per session (`KeyGenerator("AES", 256)`).
- **IV = MD5(key_raw_bytes)** (16 raw bytes).
- Mode **AES/CTR/NoPadding**, plain bytes in, standard Base64 out
  (encode/decode helpers in the app are just Base64).
- The session key reaches the server via the `key` header:
  `base64(RSA/ECB/PKCS1Padding(base64(key).encode("utf-8")))`, using the
  public key embedded in the APK:

```
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAuMQtp8+d4x3XtX03uxos/
bFm7tisY1h9Wq5Dayq8q0XAdvIgvHsLxQCsjWtL9OgRZlrBxVLllYRvevNdp3Lc9Azn
jRm7Iz/6pcgYVQCI2RafRBHlWSMYD3jheKcOv27XwvnBkRGPOEUcoA0VS/cQYCiFL4
NuRGlvVGI2o0/mgVe2lpt8UDbgarz61k+b7FyfrKYMBPxZiFvs1csGCgz5HZQicOFd
yYQNdPGWLBnHyZ/JQFwnfWkkSj6d+24e5Ow5Wf0MCectNL0UN8rZGLZeffCXsbua52d
3cnFjqpTBMFjoSe/VzfJHsFYTsyd2acI7URGKeYEE6iSn7plGVNVnJwIDAQAB
```

(This is the app's *public* key, extracted from the distributed APK.)

## Response

```
{"resps": "<base64 AES-CTR ciphertext>"}
```

Plaintext: `{"code": <int>, "message": <str>, "data": {...}}`.

| code | message | meaning |
|---|---|---|
| 0 | SUCCESS | ok |
| -1002 | 该机型不支持申请 | model not supported (v1 API only) |
| -1004 | 申请不成功，解锁申请数额已满 | **quota full** |
| -1006 | 已成功提交审核，正在审核 | under review |
| -1007 | 会员登录状态查询返回错误 | missing/invalid account token |
| -1019 | 不存在申请记录 | no application record (pre-submit) |

## Account token

`token = AccountAgent.getToken(context, "3000")` — a HeyTap *business* token
scoped to the app. Obtaining it without the phone:

- The maintained client performs the **e-mail/SMS OTP login** against the
  HeyTap UserCenter (`client-uc.heytapmobi.com`, regional hosts on
  `301 domain error`), exchanges a primary token for the business
  authorization, and caches/refreshes it. That is the supported route.
- What does **not** work on a locked device: MITM capture (the stack doesn't
  trust user CAs), patched-APK token logging (uid 1000 signature pinning),
  content-provider reads (`tokenprovider` is gone; the open provider returns
  nothing to shell).

## RE notes (for re-verification)

- Request builder: `com.coloros.deeptesting.a.i.a(String url, String body)` —
  logs tag `Utils`, method label `netonPostRequest`.
- Dispatcher: `com.coloros.deeptesting.service.RequestService.onStartCommand`
  — appends the endpoint name per `MessengerFlag`; host choice reads
  `oppo.version.exp`.
- Wrapper POJOs: `service/b` (request, 7 `@SerializedName` fields),
  `service/c` + `service/d` (response), `a/d` + `a/e` (params/resps envelope).
- Crypto: `com.coloros.deeptesting.a.a` (AesEncryptUtils), `a/f` (Base64).
- Obfuscation gotchas: `BuildConfig.HOST_*_XOR8` strings are XOR-8 encoded;
  DEX annotation values pack as `(arg<<3)|type` with 2-byte LE string indices.
- androguard 4.x: decompiler lives at
  `androguard.decompiler.decompile.DvMethod`.

A clean reference implementation of the scheme above is in
[`scripts/deeptest_api.py`](../scripts/deeptest_api.py).
