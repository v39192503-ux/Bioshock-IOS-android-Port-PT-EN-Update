# BioShock Port — PT-BR launcher update report (2026-11-30)

## v0.7.15 result
Both newly provided variants were patched with the existing PT-BR/EN launcher localization and BioShock icon/label. Signed with the same local keystore used for v0.7.14. APKs were statically validated; no Android device runtime test was performed.

| Variant | Final APK | Exact size | Package / code | versionName | min/target | ABI |
|---|---|---:|---|---|---|---|
| 0.7.15 ARM64 | BioShock-Port-v0.7.15-64bit-PT-EN.apk | 5,485,840 | com.bioshockport.cloud / 715 | 0.7.15 Port (cloud) | 29 / 34 | arm64-v8a |
| 0.7.15 ARM32 | BioShock-Port-v0.7.15-32bit-PT-EN.apk | 3,164,110 | com.bioshockport.cloud / 715 | 0.7.15 Port (cloud) | 29 / 34 | armeabi-v7a |

## Validation
- APK output exact-size matched its original source.
- Signature verified; zipalign and ZIP integrity passed.
- Package, versionCode, minSdk, targetSdk and ABI preserved.
- Label set to BioShock; versionName suffix applied.
- Launcher icon PNG present; LocaleStrings helper included.
- Native library SHA-256 hashes matched source APKs.
- Same signing certificate SHA-256 fingerprint as previous v0.7.14 signed outputs: `9e92788a6fc7391ab83dcb09d9ec36a7e2045c19c7127d135b6914de5b458f9b` (reused existing local keystore).

## Source APK hashes
- v0.7.15 ARM64 source SHA-256: `8349d7db6a1b71950b06bbc817b2be850474deab5815d036eb2073ea708ac2cf`
- v0.7.15 ARM32 source SHA-256: `37ff20c4f68c30ae816c4f947daf911527973d17e8b52e9a14a2b31ba52a1bf7`

## Final APK SHA-256
- ARM64: `ba7f4fef185319b922edaa477513690d5b8ce5f500a1756e74b2f9fd714dd40f`
- ARM32: `185b05f6659d01d1443a2956e2f1c71d387b12f8eed411b0f71e417d7f4c2601`

## Credits
Original port/developer: FrenchFritheFish — https://youtube.com/@frenchfrithefish

This is an unofficial fork/update with launcher PT-BR translation only. Project Discord: https://discord.com/invite/XbbkNR3Rf

No game files included. Static checks only; device install/launch testing is still pending.
