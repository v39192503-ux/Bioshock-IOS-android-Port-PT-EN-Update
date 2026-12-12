# AI handoff — BioShock Port PT-BR universal patcher

**Read `AI_INSTRUCTIONS_PT-BR.md` and `FUTURE_UPDATE_GUIDE_PT-BR.md` before changing this project.** The Portuguese guide is the authoritative operational procedure.

## Non-negotiable requirements
- Process exactly two original APKs from the same BioShock Port release: ARM32 (`armeabi-v7a`) and ARM64 (`arm64-v8a`). Identify ABI from native libraries, never from filenames.
- Do not pin future releases to an old versionName or source APK SHA-256. Use `tools/validate_apk_pair.py` after `tools/prepare_future_update.py`.
- Reuse the cumulative PT-BR glossary. Discover new UI strings from launcher DEX, `resources.arsc`, and supported binary XML files under `res/`.
- The default workflow is fully free and does not call a translation API. New safe strings are exported as a manual JSON review artifact; translate/review them, add the completed versioned JSON under data/, register it in data/config.json, commit, and rerun the workflow with a new output tag.
- Never translate strings marked `risky`, logic-linked strings, identifiers, commands, keys, paths, permissions, intents, crash reports, or developer diagnostics.
- Preserve placeholders, placeholder order, newlines, leading/trailing spaces, quotes, and parentheses. If validation fails, stop; never force the patch.
- Keep the stable project certificate SHA-256 `aba7a88ba1df24cbaa8e4730e073731f64a174d350e60ca6002b7a1177d91c50`. Restore the original private key only through GitHub Actions secret `BIOSHOCK_SIGNING_KEY_B64`; never commit or publish it.
- Require zero safe untranslated launcher candidates, passing self-tests for both APKs, valid stable signature, unchanged native libraries, and complete reports before publishing.
- Update the versioned glossary, root `CHANGELOG_PT-BR.md`, source ZIP, and one GitHub Release containing both APKs.

## GitHub workflow
Run **Actions → BioShock PT-BR universal update → Run workflow**. Supply the temporary input Release tag (containing the two original APKs) and a new output Release tag. If safe new strings exist, download the workflow artifact, complete its JSON translation template, register the file in data/config.json, commit it, and rerun with a new output tag. The workflow must stop rather than publish partial translations.

## Compatibility boundary
“Universal” means adaptive across future versions of this BioShock Port while the package and supported DEX/AXML structures remain compatible. Unknown DEX sections, unsupported resource pools, unexpected package/ABI, version mismatch, or any failed check require investigation and regression tests before release. Never claim installation testing unless performed on a device.
