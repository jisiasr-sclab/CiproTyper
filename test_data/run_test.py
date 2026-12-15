#!/usr/bin/env python3
"""Reproducibility smoke test for CiproTyper test_data.

Verifies SHA-256 checksums and runs all 8 reference genome assemblies in
test_data/genomes/ against the live CiproTyper server (or a local instance)
and checks every prediction against test_data/expected_output.tsv.

Usage:
    python3 run_test.py
    python3 run_test.py --url http://127.0.0.1:8000
"""
import argparse
import csv
import gzip
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent

TIER_LABELS = {
    "database": "Tier 1",
    "database_other_site": "Tier 1",
    "grammar": "Tier 2",
    "checkpoints_2_3": "Tier 2",
}


def verify_checksums() -> None:
    sums_path = HERE / "SHA256SUMS"
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected_hex, relpath = line.split(None, 1)
        fp = HERE / relpath.strip()
        actual_hex = hashlib.sha256(fp.read_bytes()).hexdigest()
        if actual_hex != expected_hex:
            raise SystemExit(f"SHA-256 mismatch for {relpath}: expected {expected_hex}, got {actual_hex}")
    print("[OK] All SHA-256 checksums verified.")


def post_fasta(base_url: str, species: str, habitat: str, fasta_gz: Path, user_agent: str) -> dict:
    boundary = "----CiproTyperTestBoundary7e2a"
    raw_fasta = gzip.decompress(fasta_gz.read_bytes())
    parts = []
    for name, val in (("species", species), ("habitat", habitat)):
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
            f"{val}\r\n".encode("utf-8")
        )
    parts.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{fasta_gz.stem}"\r\n'
        f"Content-Type: application/octet-stream\r\n\r\n".encode("utf-8")
        + raw_fasta
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(parts)
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/api/v1/predict",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}", "User-Agent": user_agent},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="https://ciprotyper.onrender.com", help="CiproTyper server base URL")
    ap.add_argument("--user-agent", default="CiproTyper-TestRunner/1.0", help=argparse.SUPPRESS)
    args = ap.parse_args()

    verify_checksums()

    meta_by_id = {}
    with (HERE / "metadata.tsv").open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            meta_by_id[row["sample_id"]] = row

    passed = 0
    total = 0
    with (HERE / "expected_output.tsv").open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            total += 1
            sid = row["sample_id"]
            habitat = meta_by_id[sid]["isolation_source"]
            res = post_fasta(args.url, row["species_code"], habitat, HERE / row["filepath"], args.user_agent)
            pred = res.get("prediction") or {}
            an = res.get("analysis") or {}
            got_sep = res.get("septatype") or pred.get("septatype") or ""
            got_call = pred.get("call") or ""
            got_st = ((an.get("mlst") or {}).get("st")) or "NA"
            raw_tier = pred.get("tier") or ""
            got_tier = TIER_LABELS.get(raw_tier, raw_tier)
            ok = (
                got_sep == row["expected_ciprotype"]
                and got_call == row["expected_ciprotyper_call"]
                and got_st == row["expected_mlst_st"]
                and got_tier == row["expected_tier"]
            )
            status = "PASS" if ok else "FAIL"
            print(f"[{status}] {sid} ({row['bvbrc_genome_id']}): ciprotype={got_sep} ST={got_st} call={got_call} tier={got_tier}")
            if ok:
                passed += 1

    print(f"\nSummary: {passed}/{total} test cases matched expected_output.tsv.")
    if passed != total:
        sys.exit(1)


if __name__ == "__main__":
    main()
