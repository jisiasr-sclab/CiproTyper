# CiproTyper Test Dataset

This directory provides a self-contained reproducibility test suite for **CiproTyper** (`https://ciprotyper.onrender.com/`), structured following standard *Bioinformatics* Application Note conventions.

It includes **8 real Enterobacterales genome assemblies** from BV-BRC (2 per species: 1 ciprofloxacin-Resistant and 1 ciprofloxacin-Susceptible), covering QRDR mutations, wild-type profiles, PMQR genes (*qnrB2* and *qnrS1*), the RecN-346 synonymous codon (`ctg`), and two unseen isolates where CiproTyper matches the laboratory phenotype while the pre-existing BV-BRC computational predictor fails.

## Directory Structure

```text
test_data/
├── README.md            # Usage instructions and test case summary
├── metadata.tsv         # Input manifest (species, source, country, year, lab & BV-BRC phenotypes)
├── expected_output.tsv  # Verified ground-truth CiproTyper predictions
├── SHA256SUMS           # Standard SHA-256 checksums for all genome files
├── run_test.py          # Automated verification script (Python 3 standard library only)
└── genomes/             # Gzip-compressed genome assemblies (.fna.gz)
```

## Test Cases

| Sample ID | Species | BV-BRC ID | Ciprotype | RecN-346 Codon | MLST | CiproTyper Call | Lab Phenotype | BV-BRC Comp. | Test Case Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `CT_ECOLI_R1` | *Escherichia coli* | `562.28840` | `L-N-I-E-L-0-0` | `ctt` | `ST10` | **Resistant** | Resistant | Resistant | QRDR triple mutation (GyrA-83L/87N + ParC-80I), database-matched Resistant |
| `CT_ECOLI_S1` | *Escherichia coli* | `562.7706` | `A-D-S-E-L-0-0` | `ctt` | `ST29` | **Susceptible** | Susceptible | Susceptible | Single GyrA-83A substitution remaining phenotypically Susceptible |
| `CT_KPNEU_R1` | *Klebsiella pneumoniae* | `573.66891` | `S-D-S-E-L-1-0` | `ctc` | `ST37` | **Resistant** | Resistant | Susceptible | Unseen PMQR-positive (qnrB2+) wild-type QRDR; CiproTyper matches Lab (Resistant) while BV-BRC computational calls Susceptible |
| `CT_KPNEU_S1` | *Klebsiella pneumoniae* | `573.15550` | `S-D-S-E-L-0-0` | `ctc` | `ST6936` | **Susceptible** | Susceptible | Susceptible | Wild-type QRDR and PMQR-negative (S-D-S-E-L-0-0), Susceptible |
| `CT_SENTE_R1` | *Salmonella enterica* | `28901.24067` | `Y-D-S-E-L-0-1` | `ctg` | `ST96` | **Resistant** | Resistant | Susceptible | Unseen PMQR-positive (qnrS1+) with GyrA-83Y and RecN-346 ctg; CiproTyper matches Lab (Resistant) while BV-BRC computational calls Susceptible |
| `CT_SENTE_S1` | *Salmonella enterica* | `149539.3503` | `F-D-S-E-L-0-0` | `cta` | `ST11` | **Susceptible** | Susceptible | Susceptible | Single GyrA-83F substitution remaining phenotypically Susceptible |
| `CT_SSONN_R1` | *Shigella sonnei* | `624.1885` | `L-D-S-E-L-0-0` | `ctt` | `ST152` | **Resistant** | Resistant | Resistant | GyrA-83L Resistant isolate (ST152) |
| `CT_SSONN_S1` | *Shigella sonnei* | `624.1954` | `S-D-S-E-F-0-0` | `ttt` | `ST152` | **Susceptible** | Susceptible | Susceptible | RecN-346F Susceptible isolate (ST152) |

## 1. Verify File Integrity

```bash
cd test_data
sha256sum -c SHA256SUMS
```

## 2. Test via the Web Server

1. Open `https://ciprotyper.onrender.com/` and go to **Predict**.
2. Decompress any assembly in `genomes/` (for example `gunzip -k genomes/kpneumoniae_573.66891.fna.gz`) or enter its BV-BRC Genome ID directly in the **BV-BRC Genome ID** tab.
3. Select the matching **Species** and **Isolation source** from `metadata.tsv` and run the prediction.
4. Compare the Ciprotype, RecN-346 codon, MLST sequence type, and phenotype call against `expected_output.tsv`.

## 3. Automated Smoke Test (API / Local Instance)

Run all 8 assemblies end-to-end against the live web server (requires Python 3.9+, no third-party packages):

```bash
python3 test_data/run_test.py
```

To test a local Docker or Uvicorn instance instead:

```bash
python3 test_data/run_test.py --url http://127.0.0.1:8000
```
