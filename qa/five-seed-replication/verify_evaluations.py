"""Rescore the V5 and V5.3 recovery archives without extracting them."""

import argparse
import hashlib
import json
import tarfile
import unicodedata
from pathlib import Path


CORE_ROOT = "results/openstax_stage2_v5_clean_claim_ladder"
MANIFEST = "artifacts/openstax_stage2_v5_clean_holdout_k4/evaluation_manifest.jsonl"
RECORDS = "per_claim_records.jsonl"
COUNT_FIELDS = ("questions", "first_answer_correct", "whole_output_correct")


def normalize_answer(answer: str) -> str:
    text = unicodedata.normalize("NFKC", answer).strip()
    if text.casefold().startswith("answer:"):
        text = text.split(":", 1)[1].strip()
    return " ".join(text.split()).strip(" \t\r\n.,;:!?").casefold()


def evaluation_identity(row):
    question = row["evaluation_question"] if "evaluation_question" in row else row["question"]
    return row["source_id"], row["claim_id"], question, tuple(row["accepted_answers"])


def score_records(stream, manifest):
    seen = set()
    first_correct = whole_correct = 0
    for line in stream:
        row = json.loads(line)
        evaluation_id = row["evaluation_id"]
        if evaluation_id in seen or manifest.get(evaluation_id) != evaluation_identity(row):
            raise ValueError(f"Repeated or mismatched evaluation ID {evaluation_id}")
        seen.add(evaluation_id)
        prediction = row["prediction"]
        first_line = next((line.strip() for line in prediction.splitlines() if line.strip()), "")
        answers = tuple(map(normalize_answer, row["accepted_answers"]))
        first_hit = normalize_answer(first_line) in answers
        whole_hit = normalize_answer(prediction) in answers
        if first_hit is not row["first_answer_field_exact_match"] or whole_hit is not row["exact_match"]:
            raise ValueError(f"Archived score differs for {evaluation_id}")
        first_correct += first_hit
        whole_correct += whole_hit
    if seen != manifest.keys():
        raise ValueError(f"Evaluated {len(seen)} of {len(manifest)} frozen questions")
    return len(seen), first_correct, whole_correct


def record_paths(metrics):
    core = {}
    for row in metrics["core_runs"]:
        condition = row["condition"]
        stage = "stage2-structured-control" if condition == "q4_source_grounded_tutorial" else "stage2-primary"
        core[f"{CORE_ROOT}/{stage}/{condition}/seed-{row['seed']}/evaluation/{RECORDS}"] = row
    for variant in metrics["prompt_formats"]:
        for row in variant["per_seed"]:
            prefix = f"{CORE_ROOT}/stage2-format-eval/{row['condition']}/seed-{row['seed']}"
            core[f"{prefix}/{variant['format']}/{RECORDS}"] = row
    mixture = {
        f"{row['condition']}/seed-{row['seed']}/evaluation/{RECORDS}": row
        for row in metrics["exploratory_mixture_pilot"]
    }
    return core, mixture


def verify_archive(path, checksum, expected, *, manifest=None, manifest_checksum=None):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != checksum:
            raise ValueError(f"SHA-256 mismatch for {path}")

        stream.seek(0)
        pending = dict(expected)
        scored = 0
        with tarfile.open(fileobj=stream, mode="r|gz") as archive:
            for item in archive:
                if not item.isfile():
                    continue
                if item.name == MANIFEST and manifest_checksum is not None:
                    content = archive.extractfile(item).read()
                    if hashlib.sha256(content).hexdigest() != manifest_checksum:
                        raise ValueError("Frozen evaluation manifest SHA-256 mismatch")
                    rows = [json.loads(line) for line in content.splitlines()]
                    manifest = {row["evaluation_id"]: evaluation_identity(row) for row in rows}
                    if len(manifest) != len(rows):
                        raise ValueError("Repeated evaluation ID in the frozen manifest")
                if item.name not in pending:
                    continue
                if manifest is None:
                    raise ValueError("Frozen evaluation manifest must precede prediction records")
                row = pending.pop(item.name)
                with archive.extractfile(item) as records:
                    result = score_records(records, manifest)
                if result != tuple(row[field] for field in COUNT_FIELDS):
                    raise ValueError(f"Counts differ from metrics.json for {item.name}")
                scored += result[0]
    if pending:
        raise ValueError(f"Missing {len(pending)} evaluation files in {path}")
    print(f"{path.name}: matched SHA-256, verified {len(expected)} evaluations and {scored:,} records")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v5_archive", type=Path, help="qa-v5-r5-evaluations.tar.gz")
    parser.add_argument("mixture_archive", type=Path, help="qa-v53-mixture-evaluations.tar.gz")
    args = parser.parse_args()

    try:
        metrics = json.loads(Path(__file__).with_name("metrics.json").read_text(encoding="utf-8"))
        provenance = metrics["provenance_sha256"]
        core, mixture = record_paths(metrics)
        manifest = verify_archive(
            args.v5_archive, provenance["orcd_v5_evaluation_archive"], core,
            manifest_checksum=provenance["evaluation_manifest"],
        )
        verify_archive(
            args.mixture_archive, provenance["orcd_v53_evaluation_archive"], mixture,
            manifest=manifest,
        )
    except (KeyError, OSError, ValueError, tarfile.TarError) as exc:
        parser.exit(1, f"Verification failed: {exc}\n")


if __name__ == "__main__":
    main()
