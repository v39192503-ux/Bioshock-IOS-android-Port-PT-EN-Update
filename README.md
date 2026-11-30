# BioShock Port — PT-BR/EN patch workspace

Private repository for localization/branding patch tooling and static build reports.

## Targets
- BioShock Port v0.7.14 ARM64 (Android 10+)
- BioShock Port v0.7.14 ARM32 (Android 10+)
- BioShock Port v0.7.2 ARM32 Android 8

## Status
All three variants were rebuilt unsigned with the Portuguese-Brazilian UI helper and branding. Static checks passed: metadata and ABI unchanged, native library hashes unchanged, ZIP integrity, helper and icon present. Signing, exact-size signed padding, and Android runtime testing are pending. The final untranslated-string audit remains, so full visual localization is not yet claimed.

## Privacy / contents
This is a private repository. It contains patch scripts, glossary, profiles and build report only. Original APKs, generated APKs, native libraries, proprietary game data, signing keys and passwords are excluded.

See BUILD_REPORT.md and patch-kit/README_PT-BR.md.
