"""Post-build ABI checks use real ZIP structure without claiming Android compatibility."""
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ANDROID = Path(__file__).resolve().parents[1] / "packaging/android"
sys.path.insert(0, str(ANDROID))
spec = importlib.util.spec_from_file_location("night_verify_apk", ANDROID / "verify_apk.py")
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)
sys.path.pop(0)


def elf(abi):
    kind, machine = verify.ELF_ABIS[abi]
    data = bytearray(20)
    data[:7] = b"\x7fELF" + bytes((kind, 1, 1))
    data[18:20] = machine.to_bytes(2, "little")
    return data


class VerifyApk(unittest.TestCase):
    def make(self, path, entries):
        with zipfile.ZipFile(path, "w") as apk:
            apk.writestr("AndroidManifest.xml", b"manifest")
            apk.writestr("classes.dex", b"dex")
            for name, data in entries:
                apk.writestr(name, data)

    def test_compiled_metadata_matches_selected_variant(self):
        def badging(package, label, activity="io.github.juanluci.starling.StarlingActivity"):
            return (f"package: name='{package}' versionCode='14'\n"
                    f"application-label:'{label}'\n"
                    f"launchable-activity: name='{activity}'  label=''\n")
        verify.verify_badging(badging("io.github.juanluci.starling", "NIGHT"))
        verify.verify_badging(badging("io.github.juanluci.starling.preview", "NIGHT Preview"), "preview")
        with self.assertRaisesRegex(ValueError, "package ID"):
            verify.verify_badging(badging("io.github.juanluci.starling", "NIGHT Preview"), "preview")
        with self.assertRaisesRegex(ValueError, "application label"):
            verify.verify_badging(badging("io.github.juanluci.starling", "Starling"))
        with self.assertRaisesRegex(ValueError, "launchable activity"):
            verify.verify_badging(badging("io.github.juanluci.starling", "NIGHT", "wrong"))

    def test_own_abi_accepts_each_arm(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "app.apk"
            for abi in ("arm64-v8a", "armeabi-v7a"):
                self.make(path, [(f"lib/{abi}/libhorizon_android.so", elf(abi))])
                verify.verify_contents(path, abi)

    def test_mixed_abi_and_wrong_elf_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "app.apk"
            primary = ("lib/armeabi-v7a/libhorizon_android.so", elf("armeabi-v7a"))
            self.make(path, [primary, ("lib/arm64-v8a/libother.so", elf("arm64-v8a"))])
            with self.assertRaisesRegex(ValueError, "Unexpected native entry"):
                verify.verify_contents(path, "armeabi-v7a")
            self.make(path, [(primary[0], elf("arm64-v8a"))])
            with self.assertRaisesRegex(ValueError, "compatible armeabi-v7a"):
                verify.verify_contents(path, "armeabi-v7a")

    def test_duplicate_or_nested_library_entries_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "app.apk"
            primary = ("lib/arm64-v8a/libhorizon_android.so", elf("arm64-v8a"))
            self.make(path, [primary, ("lib/arm64-v8a/nested/lib.so", elf("arm64-v8a"))])
            with self.assertRaisesRegex(ValueError, "Unexpected native entry"):
                verify.verify_contents(path, "arm64-v8a")
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                self.make(path, [primary, primary])
            with self.assertRaisesRegex(ValueError, "Duplicate APK entries"):
                verify.verify_contents(path, "arm64-v8a")

    def test_missing_library_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "app.apk"
            self.make(path, [])
            with self.assertRaisesRegex(ValueError, "Missing APK entry"):
                verify.verify_contents(path, "arm64-v8a")


if __name__ == "__main__":
    unittest.main()
