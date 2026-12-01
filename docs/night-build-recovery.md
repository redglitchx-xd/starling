# NIGHT Android build recovery

Status: **not yet built or verified**. Packaging unit tests do not establish that
Rust compiles, APKs install, or the client launches.

## Toolchain inventory

The existing build configuration specifies:

- Rust `1.99.1`, from `tools/ci/rust-version`, including `rust-src`, `rustfmt`,
  `clippy`, and the Rust targets `aarch64-linux-android` and
  `armv7-linux-androideabi` (installed in the corresponding CI matrix jobs).
- Android NDK `28.2.13676358` (r28c), Android SDK platform `android-36`, build
  tools `35.0.0`, and minimum Android API 26 / target API 35.
- `cargo-ndk` `3.5.4`, installed with `--locked`.
- Temurin JDK 25. The existing configuration specifies the major version, not an
  exact JDK patch release. The hosted runner supplies Android command-line tools;
  its exact revision is not pinned. Python is requested as 3.12, also without a
  patch pin. These are reproducibility limitations, not evidence of exact builds.

Android's [r28c release](https://github.com/android/ndk/releases/tag/r28c)
identifies `28.2.13676358` and lists the Linux archive at
`https://dl.google.com/android/repository/android-ndk-r28c-linux.zip` (SHA-1
`a7b54a5de87fecd125a17d54f73c446199e72a64`). CI uses `sdkmanager` rather than
this archive directly and verifies the installed NDK's `source.properties`.
The sandbox cannot reach `dl.google.com`, so the URL itself has **not** been
independently fetched or HTTP-verified here. Rust's
[1.99.1 release](https://github.com/rust-lang/rust/releases/tag/1.99.1) exists,
but `static.rust-lang.org` is likewise inaccessible from the sandbox.
No dependency version was changed.

## CI changes and limitations

`.github/workflows/android.yml` installs the above SDK packages without a
`yes | sdkmanager` pipe under `pipefail`, validates installed tools, runs pinned
Rust formatting and workspace tests before the ABI matrix, then builds and checks
ZIP integrity, library ELF ABI, compiled application ID, NIGHT label, launcher
activity, APK signature and alignment before upload. Preview APKs retain their
separate preview application ID and filename; this prevents mistaking a test-signed
build for a release. Release and nightly publication remain disabled.

The validation job and Android builds have **not** run for these changes. In this
sandbox Rust, Java, Android SDK and NDK are absent; both local ABI build attempts
stopped at the missing NDK before compilation. The GitHub Actions API exposed no
registered workflows or runs for the fork, and the Actions permissions endpoint
returned HTTP 403 for the configured integration. A runner with access to the
required downloads, and an enabled Actions configuration with permission to run the
workflow on this branch, are required. Build logs and artifacts must be inspected
before making any build or compatibility claims. Physical device installation and
runtime remain unverified.
