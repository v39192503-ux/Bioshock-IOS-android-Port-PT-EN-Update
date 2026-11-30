# BioShock Port — patch and signing report (2026-11-30)

## Latest update: 0.7.17 PT-BR

Two variants of the upstream 0.7.17 APK were localized/brand-patched, rebuilt, signed, aligned and statically validated. Original source APKs remain preserved. The APK outputs exactly match their respective source file sizes.

| Variant | Output APK | Size (bytes) | Package / code | Version | min/target | ABI |
|---|---|---:|---|---|---|---|
| 0.7.17 ARM32 | BioShock-Port-v0.7.17-32bit-PT-EN.apk | 3,178,690 | com.bioshockport.cloud / 717 | 0.7.17 Port (cloud) | 29 / 34 | armeabi-v7a |
| 0.7.17 ARM64 | BioShock-Port-v0.7.17-64bit-PT-EN.apk | 5,509,135 | com.bioshockport.cloud / 717 | 0.7.17 Port (cloud) | 29 / 34 | arm64-v8a |

## Fixes and changes carried forward
- PT-BR localization helper for LauncherActivity, BioShockActivity and QuickMenu; 260 glossary strings matched on each variant.
- Android language pt selects Brazilian Portuguese; other languages retain English.
- Launcher/app label and icon branding applied; icon 192x192 with the documented 3% centered crop.
- Internal graphics values fit, stretch, zoom, off preserved.
- Existing native libraries were verified unchanged by the static validator.
- New upstream APKs had a different cloud-build certificate; outputs were re-signed with the existing VER40 key used in 0.7.15. Certificate SHA-256: 9e92788a6fc7391ab83dcb09d9ec36a7e2045c19c7127d135b6914de5b458f9b — signature continuity verified.

## Static validation
- Exact source-size equality.
- Signature verification (apksigner) and ZIP alignment (zipalign).
- ZIP integrity and package/version/SDK/ABI checks.
- App label/version suffix and launcher icon checks.
- Native library SHA-256 hashes match originals.
- Localization helper present in DEX and 260 glossary strings matched.

## Limitations
No installation or runtime test on an Android device has been performed yet. Static checks do not guarantee every translated string has been visually reviewed.

## Older builds retained
v0.7.15, v0.7.14, and Android 8 v0.7.2 assets are kept in the previous release history.
