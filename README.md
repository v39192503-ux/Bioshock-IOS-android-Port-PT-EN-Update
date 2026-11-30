# BioShock Port — PT-BR/EN patch workspace

Private working repository for UI localization/branding patch tooling and static validation.

## Scope

- Current targets: supplied APK variants 0.7.14 ARM64, 0.7.14 ARM32, and 0.7.2 Android 8 ARM32.
- UI language switch: Portuguese (Brazil) when Android language is pt; otherwise keep English.
- Launcher label and icon branding changes only.
- Preserve package, versionCode, min/target SDK, ABI, and native library hashes.
- Originals and generated APKs are NOT tracked. No proprietary game assets, native libraries, or APK binary files are committed.

## Status

Initial audit found no LocaleStrings helper in these three APKs. Rebuild/signing is pending prerequisites and review of patch-kit compatibility against these newer variants. No APK has been modified or distributed yet.

## Local folders

originals/ stores local pristine copies; build-work/ contains temporary decompile/build work; patched-apks/ is for final output. All are excluded from Git.

See patch-kit/README_PT-BR.md for the patch-kit workflow and static checks. It was originally documented for older APK versions, so confirm current source metadata and update the per-variant profile before building.
