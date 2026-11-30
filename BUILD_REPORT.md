# BioShock Port — patch and signing report (2026-11-30)

## Final result

All three current variants are localized/brand-patched, rebuilt, signed, aligned, validated, and exactly the original APK size. Original source APKs remain unchanged. No Android device runtime test has yet been performed.

## Final APKs

| Variant | Final file | Size (exact) | Package / code | Version | min/target | ABI |
|---|---|---:|---|---|---|---|
| 0.7.14 ARM64 | BioShock-Port-v0.7.14-64bit-PT-EN.apk | 5,485,239 | com.bioshockport.cloud / 714 | 0.7.14 Port (cloud) | 29 / 34 | arm64-v8a |
| 0.7.14 ARM32 | BioShock-Port-v0.7.14-32bit-PT-EN.apk | 3,163,210 | com.bioshockport.cloud / 714 | 0.7.14 Port (cloud) | 29 / 34 | armeabi-v7a |
| 0.7.2 Android 8 | BioShock-Port-v0.7.2-Android8-PT-EN.apk | 2,978,354 | com.bioshockport.cloud / 702 | 0.7.2 Port (cloud) | 26 / 34 | armeabi-v7a |

## Validation checks passed

- Exact byte-size equality to source APK.
- Signature verification via apksigner.
- zipalign check.
- ZIP integrity.
- Package, versionCode, minSdk, targetSdk and ABI unchanged.
- Label BioShock and versionName suffix.
- Launcher PNG icon present.
- Native library SHA-256 hashes identical to original.
- LocaleStrings localization helper present in DEX.

## Localization audit

The static audit still lists unmatched literals (179 unique strings for 0.7.14, 129 for 0.7.2). Many are technical identifiers, paths, format names and symbols. Visual review in Android is needed before claiming complete visible UI translation.

## Windows signing fix

Windows Build-Tools provides apksigner.bat rather than apksigner.exe. The helper scripts now launch the .bat through cmd.exe and resolve it using ANDROID_BUILD_TOOLS. ZIP compression was raised to level 9 to fit the ARM32 0.7.14 output while preserving every entry. No functional files were removed.

The local keystore and DPAPI-encrypted password remain outside Git under the current Windows user's LocalAppData. APK binaries are not committed.

## Runtime testing

Static validation only; not yet installed/launched on a real Android device.
