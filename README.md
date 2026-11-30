# BioShock Port — PT-BR/EN patch workspace

Private working repository for UI localization/branding patch tooling and static validation.

## Targets

- 0.7.14 ARM64
- 0.7.14 ARM32
- 0.7.2 Android 8 ARM32

Localization rule: Android language pt uses Brazilian Portuguese; all other languages retain English. Branding target is launcher label BioShock and the supplied icon.

## Audit / status

- All three current variants share package com.bioshockport.cloud; only one variant can be installed at once.
- Existing patch-kit originally targeted older 0.6.x APKs. The current variants were statically decoded and audited; 0.7.14 contains additional UI literals, so the glossary was expanded with candidate UI translations.
- Rebuild/signing is pending tools and compatibility verification. No APK has been patched, signed, installed or distributed yet.

## Local workspace

The local originals/ directory holds pristine copies; build-work/ contains intermediate files; patched-apks/ is for final outputs. These folders are excluded from Git.

No APKs, native libraries, or proprietary game content are committed. See patch-kit/README_PT-BR.md for tooling and validation details; the old profiles must be replaced with metadata from the current source APKs before final builds.
