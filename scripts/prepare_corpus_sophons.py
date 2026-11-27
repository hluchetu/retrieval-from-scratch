#!/usr/bin/env python3
"""Stage a quality-routed corpus without silently accepting bad extraction."""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path

from sophons.parsers import (
    Blob,
    ExtractionArtifactStore,
    ExtractionPipeline,
    ExtractionStatus,
    default_registry,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def retrieval_text(document) -> str:
    """Render content leaves while excluding headers, footers and contents."""

    parts = [document.text_of(element).strip() for element in document.leaves()]
    return "\n\n".join(part for part in parts if part) + "\n"


def title_of(document, fallback: str) -> str:
    for element in document.leaves():
        if element.kind == "heading":
            title = " ".join(document.text_of(element).split())
            if title:
                return title
    for line in document.text.splitlines():
        if line.strip():
            return " ".join(line.split())
    return fallback


def manifest(rows: list[dict[str, object]], run_id: str) -> str:
    lines = [
        "# Corpus extraction manifest",
        "",
        f"Run: `{run_id}`. Only `accepted` documents are staged for promotion. ",
        "A quarantined document must be reviewed or re-extracted before it can enter the corpus.",
        "",
        "| Source | Title | Status | Parser | Words | Quality findings | Artifact |",
        "|---|---|---|---|---:|---|---|",
    ]
    for row in rows:
        findings = "; ".join(row.get("issues", [])) or "None detected"
        lines.append(
            f"| `{row['source']}` | {row['title']} | **{row['status']}** | "
            f"`{row.get('parser', '—')}` | {row.get('words', 0):,} | {findings} | "
            f"`{row.get('artifact', '—')}` |"
        )
    accepted = sum(row["status"] == "accepted" for row in rows)
    quarantined = sum(row["status"] == "quarantined" for row in rows)
    errors = sum(row["status"] == "error" for row in rows)
    lines += [
        "",
        "## Summary",
        "",
        f"- Accepted: {accepted}",
        f"- Quarantined: {quarantined}",
        f"- Operational errors: {errors}",
        "",
    ]
    return "\n".join(lines)


def promote(staged_docs: Path, manifest_path: Path, docs_dir: Path, run_id: str, replace: bool) -> None:
    if docs_dir.exists() and not replace:
        raise FileExistsError(
            f"{docs_dir} already exists; pass --replace-existing only after reviewing the run"
        )
    temporary = docs_dir.parent / f".{docs_dir.name}.{run_id}.tmp"
    if temporary.exists():
        raise FileExistsError(f"Promotion staging directory already exists: {temporary}")
    shutil.copytree(staged_docs, temporary)
    shutil.copy2(manifest_path, temporary / "MANIFEST.md")

    backup = None
    try:
        if docs_dir.exists():
            backup_root = PROJECT_ROOT / "work" / "corpus-backups"
            backup_root.mkdir(parents=True, exist_ok=True)
            backup = backup_root / f"docs-{run_id}"
            if backup.exists():
                raise FileExistsError(f"Corpus backup already exists: {backup}")
            docs_dir.rename(backup)
        temporary.rename(docs_dir)
    except BaseException:
        if backup is not None and backup.exists() and not docs_dir.exists():
            backup.rename(docs_dir)
        shutil.rmtree(temporary, ignore_errors=True)
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, default=PROJECT_ROOT / "raw")
    parser.add_argument("--docs-dir", type=Path, default=PROJECT_ROOT / "docs")
    parser.add_argument(
        "--artifacts-dir", type=Path, default=PROJECT_ROOT / "work" / "extraction-artifacts"
    )
    parser.add_argument("--runs-dir", type=Path, default=PROJECT_ROOT / "work" / "corpus-runs")
    parser.add_argument("--run-id")
    parser.add_argument("--promote", action="store_true")
    parser.add_argument("--replace-existing", action="store_true")
    args = parser.parse_args()

    run_id = args.run_id or datetime.now(UTC).strftime("corpus-%Y%m%dT%H%M%SZ")
    run_dir = args.runs_dir / run_id
    if run_dir.exists():
        raise SystemExit(f"Run already exists: {run_dir}")
    staged_docs = run_dir / "docs"
    staged_docs.mkdir(parents=True)

    sources = sorted(args.raw_dir.glob("*.pdf"))
    if not sources:
        raise SystemExit(f"No PDF files found in {args.raw_dir}")

    pipeline = ExtractionPipeline(default_registry(layout=True))
    store = ExtractionArtifactStore(args.artifacts_dir)
    rows: list[dict[str, object]] = []

    print(f"Run {run_id}: {len(sources)} PDF files")
    for position, source in enumerate(sources, start=1):
        print(f"[{position}/{len(sources)}] {source.name}", flush=True)
        blob = Blob.from_path(source)
        try:
            result = pipeline.extract(blob)
            artifact = store.save(blob, result, run_id=f"{run_id}-{source.stem}")
            text = retrieval_text(result.document)
            issues = [issue.code for issue in result.quality.issues]
            row = {
                "source": source.relative_to(PROJECT_ROOT).as_posix(),
                "title": title_of(result.document, source.stem),
                "status": result.status.value,
                "parser": result.attempt.parser,
                "verdict": result.quality.verdict.value,
                "words": len(text.split()),
                "issues": issues,
                "artifact": artifact.path.relative_to(PROJECT_ROOT).as_posix(),
                "checksum": blob.checksum,
            }
            if result.status is ExtractionStatus.ACCEPTED:
                (staged_docs / f"{source.stem}.txt").write_text(text, encoding="utf-8")
            print(
                f"    {row['status']}: {row['parser']} ({row['verdict']})"
                + (f" — {', '.join(issues)}" if issues else ""),
                flush=True,
            )
        except Exception as error:
            row = {
                "source": source.relative_to(PROJECT_ROOT).as_posix(),
                "title": source.stem,
                "status": "error",
                "parser": None,
                "verdict": None,
                "words": 0,
                "issues": [type(error).__name__],
                "error": str(error),
            }
            print(f"    error: {type(error).__name__}: {error}", flush=True)
        rows.append(row)

    report = {
        "schema_version": "corpus-run-v2",
        "run_id": run_id,
        "created_at": datetime.now(UTC).isoformat(),
        "sources": rows,
    }
    report_path = run_dir / "corpus.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    manifest_path = run_dir / "MANIFEST.md"
    manifest_path.write_text(manifest(rows, run_id), encoding="utf-8")

    blocked = [row for row in rows if row["status"] != "accepted"]
    if args.promote:
        if blocked:
            raise SystemExit(
                f"Promotion refused: {len(blocked)} of {len(rows)} documents are not accepted. "
                f"Review {manifest_path}"
            )
        promote(staged_docs, manifest_path, args.docs_dir, run_id, args.replace_existing)
        print(f"Promoted {len(rows)} documents to {args.docs_dir}")
    else:
        print(f"Report: {manifest_path}")
        print(f"Accepted staging: {staged_docs}")
        if blocked:
            print(f"Promotion blocked: {len(blocked)} document(s) need attention")


if __name__ == "__main__":
    main()
