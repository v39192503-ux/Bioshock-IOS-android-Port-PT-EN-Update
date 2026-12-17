# BioShock iOS/Android Port — PT-EN Update

**Unofficial fork/update:** this project adds Brazilian Portuguese (PT-BR) localization to the port's launcher/UI. The original port and underlying work belong to **FrenchFritheFish**.

## Latest published APK release - v0.9.76-ptbr-ver40

Download the latest signed PT-BR APKs from the [v0.9.76-ptbr-ver40 GitHub Release](../../releases/tag/v0.9.76-ptbr-ver40):
- **ARM64 (64-bit), Android 10+** - BioShock Port v0.8.7 PT-BR
- **ARM32 (32-bit), Android 10+** - BioShock Port v0.8.7 PT-BR

The v0.9.76 update includes the ARM32 and ARM64 PT-BR APKs, verified signing identity, preserved native libraries, and GitHub Actions integrity checks. Physical-device testing remains separate. To keep the Release download area clean, technical reports, inventories, untranslated-string audits, the version changelog, signature report, and public patcher snapshot are archived in [release-artifacts/v0.9.76/](release-artifacts/v0.9.76/).

## Installation tutorial

An installation tutorial is available here:
https://github.com/v39192503-ux/Bioshock-IOS-android-Port-PT-EN-Update/releases/tag/ptbr-launcher-update-1

## Source code and automated updates

The complete public patcher source is maintained in:
[`patch-kit/bioshock_patcher_project/`](patch-kit/bioshock_patcher_project/)

It includes the DEX/AXML patcher, translation tables, safety checks, independent tests, source documentation and the future-update guide.

New APK versions must be processed through **GitHub Actions** using the workflow **BioShock PT-BR update**. The workflow:
1. Downloads the two original APKs from a temporary GitHub release.
2. Generates APK inventories and untranslated-string reports.
3. Runs the independent self-tests.
4. Applies the PT-BR patch without changing native libraries.
5. Verifies the project signing certificate and APK integrity.
6. Publishes the two signed APKs, reports and public source archive in a new GitHub release.

### Required signing secret

The repository Actions secret `BIOSHOCK_SIGNING_KEY_B64` contains the Base64 encoding of the project's original private PEM signing key.

The private key must never be committed, uploaded as a release asset, or included in the public source archive. The public certificate is included for signature verification. The stable certificate SHA-256 is:

`aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`

### Running an update

1. Upload exactly the two untouched original APKs as assets to a temporary GitHub release.
2. Open **Actions → BioShock PT-BR update → Run workflow**.
3. Enter the temporary input release tag and the new output release tag.
4. Wait for all audit, test, patch and signature checks to pass. Only then is the final release created.

See [FUTURE_UPDATE_GUIDE_PT-BR.md](patch-kit/bioshock_patcher_project/FUTURE_UPDATE_GUIDE_PT-BR.md) for the complete procedure and safety rules.

## Bug reports / support

If you encounter bugs in the original port, please report them to the original developer in the official Discord server:
https://discord.com/invite/XbbkNR3Rf

## Credits — original developer

All credit for the original BioShock iOS/Android port and underlying work goes to **FrenchFritheFish**:
- YouTube: https://youtube.com/@frenchfrithefish

This repository is an unofficial fork/update and does not claim ownership of the original port or game content. Our contribution is PT-BR launcher translation/patching and release packaging.

## Community / Discord

Official project Discord server:
https://discord.com/invite/XbbkNR3Rf

## Notes

Use your own legally obtained game files where required. No game data or original game files are included in the public source.
