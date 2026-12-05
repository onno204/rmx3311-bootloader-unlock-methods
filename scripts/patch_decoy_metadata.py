#!/usr/bin/env python3
"""Patch the OPLocalUpdate "fake rollback" decoy for your own model.

The decoy (e.g. the community `RMX3312_assistant_in.zip`) is a metadata-only
OTA package whose job is to pass the local updater's *selection* checks; the
real firmware is swapped in at install time (see ../docs/04-cn-crossflash.md).

This script rewrites the model-identifying strings in BOTH
`META-INF/com/android/metadata` and `META-INF/com/android/metadata.pb`
using SAME-LENGTH replacements, which keeps the length-prefixed protobuf
valid:

    RMX3312 -> RMX3311   (7 -> 7 chars)
    216B2   -> 216B3     (project number)

OPLocalUpdate does not verify OTA signatures (the decoy carries none), so
patching is safe.

Usage:
    python patch_decoy_metadata.py <extracted-decoy-dir> <output-ota.zip> \
        [--map RMX3312=RMX3311 --map 216B2=216B3]

If your target strings differ in length you must rewrite metadata.pb properly
(protobuf-aware edit) instead of this byte-level patch.
"""
import argparse, pathlib, sys, zipfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src_dir", type=pathlib.Path)
    ap.add_argument("out_zip", type=pathlib.Path)
    ap.add_argument("--map", action="append", default=[],
                    help="OLD=NEW same-length replacement (repeatable)")
    args = ap.parse_args()

    maps = []
    for m in args.map or ["RMX3312=RMX3311", "216B2=216B3"]:
        old, new = m.split("=", 1)
        if len(old) != len(new):
            sys.exit(f"replacement must be same length: {old!r} -> {new!r}")
        maps.append((old.encode(), new.encode()))

    zf = zipfile.ZipFile(args.out_zip, "w", zipfile.ZIP_STORED)
    for path in sorted(args.src_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = str(path.relative_to(args.src_dir))
        data = path.read_bytes()
        if rel.endswith(("metadata", "metadata.pb", "payload_properties.txt")):
            for old, new in maps:
                n = data.count(old)
                data = data.replace(old, new)
                if n:
                    print(f"{rel}: {n}x {old.decode()} -> {new.decode()}")
        zf.writestr(rel, data)
    zf.close()
    print(f"wrote {args.out_zip} ({args.out_zip.stat().st_size} bytes)")

    # sanity: no stale model strings left in the metadata files
    with zipfile.ZipFile(args.out_zip) as z:
        for name in z.namelist():
            if name.endswith(("metadata", "metadata.pb")):
                for old, _ in maps:
                    if old in z.read(name):
                        sys.exit(f"stale {old.decode()} still present in {name}")
    print("ok: metadata consistent")


if __name__ == "__main__":
    main()
