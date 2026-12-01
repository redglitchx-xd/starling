# NIGHT: Android transition and release readiness

NIGHT is the intended identity for this independent, Android-focused Minecraft PvP
client. It is not an official Minecraft product and is not approved by or associated
with Mojang or Microsoft. Minecraft, Mojang and Microsoft names and assets belong to
their respective owners.

**Transition status:** this checkout is not yet a fully rebranded NIGHT release.
The Android application label, launcher header and Android icon use NIGHT branding; other
launcher and in-game strings, package identity, settings, documentation, updater and release artifacts still require an
integrated migration. Existing application IDs, data paths and protocol names must
not be changed casually: upgrades, saved data, file associations and native mods
may depend on them. The requested NIGHT Performance Engine, its four profiles and
PvP HUD are not implemented here. The resource and shader catalog headings now use
the requested NIGHT names, but their functionality and compatibility still require
validation. See [development audit](night-development-audit.md).

## Android ABI investigation

The existing `packaging/android/build_apk.py` has separate targets for arm64-v8a,
armeabi-v7a, x86 and x86_64. It uses per-target Rust/NDK triples and places native
libraries under one ABI in each APK. Packaging now checks the ELF class, byte order
and machine for each native library and rejects native libraries in the resource-only
base APK. This catches a wrong-architecture library, but does **not** prove that a
library's dependencies, Android API level, instruction set, alignment or page-size
compatibility are correct. Android selects the appropriate ABI when presented with a
compatible package; distributing separate APKs still requires the distributor or
updater to select correctly. See [Android architectures](android-armv7.md) for the
existing target-specific constraints, including x86 resource preparation.

No APK has been built, signed, installed or tested on hardware as part of this
transition. In particular, neither ARM32 launch compatibility nor ARM64 performance
improvement is established. The requested `NIGHT-Android-arm64-v8a.apk` and
`NIGHT-Android-armeabi-v7a.apk` artifact names are configured, but no artifacts have been
produced or validated here. Automatic release and nightly publication are disabled. The inherited updater still queries
upstream repositories, but now only recognizes NIGHT-named assets; configure a NIGHT-owned
update source before release. Release work must
validate signing, native dependency closure and actual launches on both ARM ABIs,
including ARM32-only hardware; x86 targets require their own validation. Do not
publish unvalidated builds as supported.

## Performance engineering still needed

The existing client has device-related settings and performance instrumentation,
including frame-time and thermal sampling in `crates/horizon-client/src/game/starling/perf_lab.rs`.
First-start defaults now conservatively select the existing Low tier if RAM is readable but
CPU frequency is not or available memory is below 256 MiB. This is not the requested adaptive engine. Before enabling automatic profiles,
measure RAM, available storage, memory pressure, Android version, CPU ABI, graphics
API and GPU capabilities and thermal status where the platform exposes them. Treat
unavailable values as unknown, not as evidence of capability. Use measured physical
memory and storage capacity—not free storage alone—for the proposed 2 GB / 32 GB
profile, with a user override and conservative fallback.

For ARM32 audit pointer/integer conversions, allocation sizes, fragmentation,
alignment, native dependencies and texture budgets; for ARM64 evaluate NEON and
other optimizations only where safe and measured. Benchmark chunk loading and
meshing, textures, caching, entities, particles, HUD, background work, pacing,
allocations and startup against the same workloads on real devices. Record device,
ABI, graphics API, settings, frame-time percentiles, memory and thermal conditions.
Performance claims require reproducible before/after results, not compilation flags.

## Copyright and third-party attribution

Copyright (c) 2026 NIGHT. All rights reserved. This notice applies only to original
NIGHT-authored material in this document, not to pre-existing project or third-party
material. Existing ownership and license terms remain intact; see [LICENSE](../LICENSE),
[LICENSES](../LICENSES/) and [third-party notices](../THIRD_PARTY_NOTICES.md).
The existing license includes required notices and terms for the inherited project;
branding changes do not transfer ownership or replace those terms.

## Supplied visual identity

The Android icon uses the supplied N mark (`packaging/android/brand/night-mark-source.png`),
resized for the existing Android density buckets. The supplied wordmark spells NIGHTY rather
than NIGHT, so it is not used as a NIGHT wordmark. The image was supplied by the user; no
claim of ownership or license beyond that provenance is made here. Confirm rights and
provide a NIGHT wordmark before release.
