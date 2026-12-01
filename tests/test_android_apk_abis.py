"""APK ABI entries are consumed by Android's native-library installer."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("starling_apk_abis", ROOT / "packaging/android/build_apk.py")
apk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(apk)


def elf(abi):
    elf_class, machine = apk.ELF_ABIS[abi]
    header = bytearray(20)
    header[:4] = b"\x7fELF"
    header[4:7] = bytes((elf_class, 1, 1))
    header[18:20] = machine.to_bytes(2, "little")
    return bytes(header)


class ApkAbis(unittest.TestCase):
    def test_release_and_preview_names_are_distinct(self):
        self.assertEqual(apk.apk_filename("arm64-v8a"), "NIGHT-Android-arm64-v8a.apk")
        self.assertEqual(apk.apk_filename("armeabi-v7a"), "NIGHT-Android-armeabi-v7a.apk")
        self.assertEqual(apk.apk_filename("arm64-v8a", "preview"),
                         "NIGHT-Android-preview-arm64-v8a.apk")
        with self.assertRaises(ValueError):
            apk.apk_filename("unknown")
        with self.assertRaises(ValueError):
            apk.apk_filename("arm64-v8a", "unknown")

    def test_rejects_mismatched_or_invalid_native_library(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            base, output = root / "base.apk", root / "output.apk"
            with zipfile.ZipFile(base, "w") as archive:
                archive.writestr("AndroidManifest.xml", b"manifest")
            library, dex = root / "lib.so", root / "classes.dex"
            dex.write_bytes(b"dex")
            for data in (elf("arm64-v8a"), b"invalid"):
                library.write_bytes(data)
                with self.assertRaisesRegex(ValueError, "armeabi-v7a"):
                    apk.add_code(base, {library.name: library}, dex, output, "armeabi-v7a")
                self.assertFalse(output.exists())

    def test_rejects_native_libraries_in_base(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            base = root / "base.apk"
            with zipfile.ZipFile(base, "w") as archive:
                archive.writestr("lib/x86/lib.so", elf("x86"))
            with self.assertRaisesRegex(ValueError, "Base APK"):
                apk.add_code(base, {}, root / "classes.dex", root / "output.apk", "arm64-v8a")

    def test_native_libraries_are_packaged_only_under_the_selected_abi(self):
        for abi in ("arm64-v8a", "armeabi-v7a", "x86", "x86_64"):
            with self.subTest(abi=abi), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                base, output = root / "base.apk", root / "output.apk"
                with zipfile.ZipFile(base, "w") as archive:
                    archive.writestr("AndroidManifest.xml", b"manifest")
                library, dex = root / "libhorizon_android.so", root / "classes.dex"
                library.write_bytes(elf(abi))
                dex.write_bytes(b"dex bytecode")
                apk.add_code(base, {library.name: library}, dex, output, abi)
                with zipfile.ZipFile(output) as archive:
                    self.assertEqual(set(archive.namelist()), {
                        "AndroidManifest.xml", "classes.dex", f"lib/{abi}/libhorizon_android.so",
                    })
                    self.assertEqual(archive.read(f"lib/{abi}/libhorizon_android.so"), elf(abi))
                    self.assertEqual(archive.read("AndroidManifest.xml"), b"manifest")


if __name__ == "__main__":
    unittest.main()
