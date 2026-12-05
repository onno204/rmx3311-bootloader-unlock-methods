#!/usr/bin/env python3
"""Realme Deep Testing API v2 reference client (targa-0516 protocol).

A minimal, dependency-light implementation of the protocol documented in
../docs/06-api-protocol.md. Device values are placeholders — fill in your own
(or read them from the phone):

    adb shell cat /proc/oplusVersion/serialID   -> chipId  (needs root/system
                                                     on some builds; the adb
                                                     serial is usually the same
                                                     8-hex value)
    adb shell getprop ro.serialno
    adb shell getprop ro.build.version.ota      -> otaVersion
    IMEI slot 0                                 -> udid

The `token` is the HeyTap business token (app id 3000). Obtaining it is the
hard part on a locked device — see ../docs/06-api-protocol.md; the maintained
client https://github.com/mikoker/deeptest can log in via e-mail OTP and its
auth.json contains this token.

Usage:
    python deeptest_api.py get-all-status
    python deeptest_api.py apply-unlock
"""
import base64, hashlib, json, os, sys
from Crypto.Cipher import AES, PKCS1_v1_5
from Crypto.PublicKey import RSA
import urllib.request

# Public key embedded in com.coloros.deeptesting (used to wrap the session key).
RSA_PUB_B64 = ("MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAuMQtp8+d4x3XtX03uxos/"
               "bFm7tisY1h9Wq5Dayq8q0XAdvIgvHsLxQCsjWtL9OgRZlrBxVLllYRvevNdp3Lc9Azn"
               "jRm7Iz/6pcgYVQCI2RafRBHlWSMYD3jheKcOv27XwvnBkRGPOEUcoA0VS/cQYCiFL4"
               "NuRGlvVGI2o0/mgVe2lpt8UDbgarz61k+b7FyfrKYMBPxZiFvs1csGCgz5HZQicOFd"
               "yYQNdPGWLBnHyZ/JQFwnfWkkSj6d+24e5Ow5Wf0MCectNL0UN8rZGLZeffCXsbua52d"
               "3cnFjqpTBMFjoSe/VzfJHsFYTsyd2acI7URGKeYEE6iSn7plGVNVnJwIDAQAB")

ENDPOINTS = ("apply-unlock", "get-all-status", "check-approve-result",
             "update-client-lock-status", "lock-client")

CFG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "deeptest_cfg.json")

DEFAULT_CFG = {
    "base": "https://lk.realmemobile.com/api/v2/",   # lkf. if 'oppo.version.exp'
    "chipId": "<serialID>",        # /proc/oplusVersion/serialID
    "udid": "<imei-slot-0>",
    "model": "RMX3310",
    "otaVersion": "RMX3310_11.C.05_1050_202211211930",
    "token": "<heytap-business-token-app-3000>",
    "clientLockStatus": 0,
    "operator": "",
    "language": "en-US",
    "romVersion": "RMX3310_11_C.05",
    "colorOSVersion": "",
    "androidVersion": "13",
    "trackRegion": "",
    "uRegion": "",
}


class DeepTestClient:
    def __init__(self, cfg):
        self.base = cfg["base"]
        self.aes_key = os.urandom(32)
        self.iv = hashlib.md5(self.aes_key).digest()
        key_b64 = base64.b64encode(self.aes_key).decode()
        rsa = RSA.import_key(base64.b64decode(RSA_PUB_B64))
        self.key_header = base64.b64encode(
            PKCS1_v1_5.new(rsa).encrypt(key_b64.encode())).decode()
        self.payload_base = {
            "chipId": cfg["chipId"],
            "udid": cfg["udid"],
            "model": cfg["model"],
            "otaVersion": cfg["otaVersion"],
            "token": cfg["token"],
            "clientLockStatus": cfg.get("clientLockStatus", 0),
            "operator": cfg.get("operator", ""),
        }
        self.headers = {
            "model": cfg["model"],
            "otaVersion": cfg["otaVersion"],
            "language": cfg.get("language", "en-US"),
            "key": self.key_header,
            "romVersion": cfg.get("romVersion", ""),
            "colorOSVersion": cfg.get("colorOSVersion", ""),
            "androidVersion": cfg.get("androidVersion", ""),
            "trackRegion": cfg.get("trackRegion", ""),
            "uRegion": cfg.get("uRegion", ""),
            "Content-Type": "application/json; charset=utf-8",
        }

    def _aes(self, data: bytes) -> bytes:
        return AES.new(self.aes_key, AES.MODE_CTR,
                       nonce=self.iv[:8], initial_value=self.iv[8:]).encrypt(data)

    def post(self, endpoint, extra=None):
        payload = dict(self.payload_base)
        payload.update(extra or {})
        plain = json.dumps(payload, separators=(",", ":")).encode()
        body = json.dumps(
            {"params": base64.b64encode(self._aes(plain)).decode()}).encode()
        req = urllib.request.Request(self.base + endpoint, data=body,
                                     headers=self.headers, method="POST")
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode()
        env = json.loads(raw)
        resp = env.get("resps")
        if not resp:
            return {"_raw": raw}
        return json.loads(self._aes(base64.b64decode(resp)).decode("utf-8", "replace"))


def main():
    cfg = dict(DEFAULT_CFG)
    if os.path.exists(CFG_PATH):
        with open(CFG_PATH) as f:
            cfg.update(json.load(f))
    client = DeepTestClient(cfg)
    for ep in sys.argv[1:] or ["get-all-status"]:
        if ep not in ENDPOINTS:
            print(f"unknown endpoint {ep!r}; one of {ENDPOINTS}", file=sys.stderr)
            continue
        try:
            print(ep, "->", json.dumps(client.post(ep), ensure_ascii=False))
        except Exception as e:
            print(ep, "ERR", type(e).__name__, e)


if __name__ == "__main__":
    main()
