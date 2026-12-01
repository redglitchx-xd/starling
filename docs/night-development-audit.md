# NIGHT development audit

This audit records work in progress, not a release or compatibility certification.
NIGHT is an independent third-party project, not an official Minecraft product or
associated with Mojang or Microsoft. Minecraft, Mojang and Microsoft trademarks
and assets belong to their respective owners. Inherited and third-party code and
assets retain their existing copyright notices and licenses: see [LICENSE](../LICENSE),
[LICENSES](../LICENSES/) and [third-party notices](../THIRD_PARTY_NOTICES.md).

## Branding

The Android label and supplied N icon, launcher header and window title, launcher
setup/exit labels, resource and shader headings and settings heading use NIGHT.
The resource and shader catalog headings are labels for existing functionality;
they do not certify any individual pack or GPU. The supplied banner says NIGHTY,
not NIGHT, and is not used as a NIGHT wordmark.

A tracked-file search for inherited Starling/Horizon names finds thousands of files.
These include player-facing strings and old documentation still requiring review,
but also internal crate names, Android component and application IDs, paths,
network services, file formats, historical references, upstream attributions and
licenses. They cannot safely be mass-replaced. In particular, changing the Android
application ID or storage folder without migration would strand existing user data;
changing upstream service names or attribution would misrepresent their ownership.
The old README and release notes are not a NIGHT release announcement. A search
for the two explicitly prohibited names found no exact branding references (two
substring matches were unrelated occurrences of “declared network” and “shared
network”). Audit translations, about/credits, icons and launcher/game screens before
calling the rebrand complete.

## Performance and PvP status

The existing first-start mobile tier now considers low available memory as well as
RAM and CPU frequency; below 256 MiB available it selects the existing low tier.
Unknown available memory is not treated as zero. This is a one-time heuristic, not
runtime pressure handling, and has not been benchmarked. Existing thermal and
frame-time probes, graphics defaults and culling facilities are not a unified NIGHT
Performance Engine. Cache pressure limits, unloading, adaptive thermal handling and
the four requested profiles remain to be implemented and measured.

The requested NIGHT PvP HUD has not been implemented or verified. Existing game and
debug UI may expose some of these values but that does not establish that the named
HUD, live data accuracy, settings or multiplayer behavior satisfy the specification.

## Resource packs and shaders

The existing launcher already searches Modrinth resource packs and routes installs
through the inherited content installer, which records source and checksum; this work
did not add a general mod downloader. This path needs real-device and end-to-end
network testing, especially dependency handling and pack compatibility. Shader
catalog and compatibility paths also predate this work; safe fallback across
unsupported devices remains to be audited and tested.

## Build and release gates

The Android CI matrix already installs Java 25, the pinned SDK/NDK and Rust targets
and builds each ABI separately. It now runs packaging unit tests and checks each APK
for a single ABI, matching ELF headers, ZIP integrity, signature and alignment before
upload. Such checks do not prove dependency closure, graphics compatibility or
successful installation and launch. The workflows have not been run for this change.
Release and nightly publication remain disabled. Release signing, an owned update
source and real ARM32/ARM64 device testing are still required; no performance gain
or device compatibility is claimed.

Copyright (c) 2026 NIGHT. All rights reserved. This notice applies only to original
NIGHT-authored text in this document and not to inherited or third-party material.
