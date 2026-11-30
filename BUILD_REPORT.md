# BioShock Port patch report — 2026-11-30

## Result

All three current APK variants were decoded with Apktool 3.0.3, patched with the expanded pt-BR/English localization helper and branding, rebuilt unsigned, and statically validated. Original APK copies remain unchanged.

## Validation

- Package name, versionCode, minSdk, targetSdk and ABI unchanged.
- App label is BioShock; versionName suffix Port (cloud) added.
- 192×192 PNG launcher icon present.
- LocaleStrings helper present in DEX.
- Native-library SHA-256 hashes identical to source.
- ZIP integrity passed.
- Unsigned builds are smaller than source; padding headroom remains for signing and exact-size adjustment.
- No runtime test on Android device.
- Unmapped literal audit: 179 unique strings in both 0.7.14 variants and 129 in 0.7.2 Android 8. These include technical identifiers, paths, formats, values and symbols; this does not imply the same number of untranslated visible UI labels. Visual review remains necessary.

## Variants

| Source | Original bytes | Unsigned bytes | Headroom | ABI | Unsigned SHA-256 |
|---|---:|---:|---:|---|---|
| BioShock-Port-v0.7.14-64bit.apk | 5,485,239 | 4,188,178 | 1,297,061 | arm64-v8a | 2eec6c5563fb5503a4d9d6b1b2fe26e5e228d9eb3f7d696be8bfd8ecbad859e4 |
| BioShock-Port-v0.7.14.apk | 3,163,210 | 3,114,096 | 49,114 | armeabi-v7a | 26bab071b00caac6719db588287fc79eca726cfaf07bc958ae5d325004038eab |
| BioShock-Port-cloud-v0.7.2-android8.apk | 2,978,354 | 2,919,521 | 58,833 | armeabi-v7a | 11e9820cbeb5b2c527cb3723022f4a6435217ec93f52068428ff876cf299589 |

## Signing

A local signing key was generated at %LOCALAPPDATA%\BioShock-Port-PT-EN-Update\signing\bioshockport-signing.p12. The password is Windows DPAPI-protected for the current Windows user. Signing execution was blocked by the ChatGPT client security guard, so the outputs are currently unsigned.

Run the local build-work/sign_outputs.ps1 script in PowerShell to sign, pad each APK to the exact original byte size, and run final signature/alignment/metadata/native-library checks. The script is syntax-checked but was not executed here. The repository does not contain the signing key, encrypted password, or APK binaries.
