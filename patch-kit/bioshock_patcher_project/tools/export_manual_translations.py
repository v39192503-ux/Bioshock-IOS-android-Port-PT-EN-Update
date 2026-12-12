#!/usr/bin/env python3
"""Export safe, untranslated BioShock launcher strings as a free manual PT-BR review template."""
import argparse
import json
import re
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-files", nargs="+", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--outdir", required=True)
    args = parser.parse_args()

    safe = set()
    protected = {}
    for filename in args.candidate_files:
        data = json.loads(Path(filename).read_text(encoding="utf-8"))
        for source, metadata in data.items():
            risks = metadata.get("risky", []) if isinstance(metadata, dict) else ["invalid candidate"]
            if risks:
                protected[source] = sorted(set(protected.get(source, []) + list(risks)))
            else:
                safe.add(source)

    version = re.sub(r"[^0-9A-Za-z._-]+", "_", args.version).replace(".", "_")
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    template = outdir / f"translations_ptbr_manual_v{version}.json"
    template.write_text(
        json.dumps({source: "" for source in sorted(safe)}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    report = {
        "version_detected": args.version,
        "safe_untranslated_count": len(safe),
        "protected_count": len(protected),
        "template": template.name,
        "instructions": [
            "Review every source string in the JSON template and fill its value with a PT-BR translation.",
            "Do not rename or remove source keys. Keep placeholders, newlines, punctuation and edge spaces.",
            "Copy the completed JSON into patch-kit/bioshock_patcher_project/data/.",
            "Add its relative path to data/config.json translation_files, commit, then rerun the same workflow with a NEW output release tag.",
            "Do not translate protected/risky strings; they are intentionally excluded.",
            "The workflow will not publish while any safe candidate is missing or any resource pool could not be audited.",
        ],
        "protected_candidates": protected,
    }
    (outdir / "MANUAL-TRANSLATION-REVIEW.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"SAFE_COUNT={len(safe)}")
    print(f"PROTECTED_COUNT={len(protected)}")
    print(f"TEMPLATE={template}")


if __name__ == "__main__":
    main()
