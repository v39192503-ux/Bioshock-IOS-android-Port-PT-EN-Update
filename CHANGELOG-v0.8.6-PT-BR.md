# BioShock Port v0.8.6 — PT-BR patch

## Base APKs

- Original version: `0.8.6`
- Package: `com.bioshockport.cloud`
- Minimum Android: 10 (minSdk 29)
- Target SDK: 34
- Variants: ARM64 (`arm64-v8a`) and ARM32 (`armeabi-v7a`)

## PT-BR update

- Reuse the project's existing PT-BR translation tables.
- Add a versioned translation table for new launcher settings and restart messages found in v0.8.6.
- Keep internal identifiers, file names, intents, cheat tokens, device/button names and diagnostic strings protected from forced translation.
- Preserve the original package, version, DEX method/type structure and native libraries.
- Sign with the project's stable certificate so an existing installation can update in place.

## Validation

This changelog is finalized only after the GitHub Actions workflow completes. The release must include the original APK inventories, untranslated-candidate reports, patch reports, independent test results, APK hashes and the public source archive.

A physical-device installation/launch test is reported separately and must not be inferred from a successful CI run.
