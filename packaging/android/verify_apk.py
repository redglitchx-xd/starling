#!/usr/bin/env python3
"""Check a signed Android APK's native ABI contents and ZIP integrity.

This is a packaging check, not evidence of runtime or hardware compatibility.
"""
import argparse
import re
from collections import Counter
from pathlib import Path
import subprocess
import zipfile

from build_apk import APPLICATION_ID, ELF_ABIS, LABEL, LIBRARY, VARIANTS, validate_native_header


def verify_contents(path, abi):
    if abi not in ELF_ABIS:
        raise ValueError(f"Unsupported Android ABI: {abi}")
    with zipfile.ZipFile(path) as apk:
        names = apk.namelist()
        duplicates = [name for name, count in Counter(names).items() if count > 1]
        if duplicates:
            raise ValueError(f"Duplicate APK entries: {', '.join(duplicates)}")
        for required in ("AndroidManifest.xml", "classes.dex", f"lib/{abi}/lib{LIBRARY}.so"):
            if required not in names:
                raise ValueError(f"Missing APK entry: {required}")
        for name in names:
            if not name.startswith("lib/") or name.endswith("/"):
                continue
            parts = name.split("/")
            if len(parts) != 3 or parts[1] != abi or not parts[2].endswith(".so"):
                raise ValueError(f"Unexpected native entry: {name}")
            with apk.open(name) as library:
                validate_native_header(library.read(20), abi, name)
        corrupt = apk.testzip()
        if corrupt:
            raise ValueError(f"Corrupt APK entry: {corrupt}")


def verify_badging(badging, variant=None):
    """Check Android's compiled package metadata, not the source manifest."""
    suffix, label_suffix = VARIANTS[variant] if variant else ("", "")
    expected_package = APPLICATION_ID + suffix
    expected_label = LABEL + label_suffix
    package = re.search(r"^package: name='([^']+)'", badging, re.MULTILINE)
    label = re.search(r"^application-label:'([^']*)'", badging, re.MULTILINE)
    launch = re.search(r"^launchable-activity: name='([^']+)'", badging, re.MULTILINE)
    if not package or package.group(1) != expected_package:
        raise ValueError(f"APK package ID must be {expected_package}")
    if not label or label.group(1) != expected_label:
        raise ValueError(f"APK application label must be {expected_label}")
    if not launch or launch.group(1) != "io.github.juanluci.starling.StarlingActivity":
        raise ValueError("APK does not expose the expected launchable activity")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--abi", choices=ELF_ABIS, required=True)
    parser.add_argument("--apksigner", type=Path, required=True)
    parser.add_argument("--zipalign", type=Path, required=True)
    parser.add_argument("--aapt", type=Path, required=True)
    parser.add_argument("--variant", choices=VARIANTS)
    args = parser.parse_args()
    verify_contents(args.apk, args.abi)
    badging = subprocess.check_output([str(args.aapt), "dump", "badging", str(args.apk)], text=True)
    verify_badging(badging, args.variant)
    subprocess.run([str(args.apksigner), "verify", "--verbose", str(args.apk)], check=True)
    subprocess.run([str(args.zipalign), "-c", "-P", "16", "4", str(args.apk)], check=True)
    print(f"Verified packaging, identity, signature and alignment for {args.abi}: {args.apk}")


if __name__ == "__main__":
    main()
