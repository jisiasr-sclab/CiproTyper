# CiproTyper software architecture and installation

This document explains how CiproTyper processes a request, stores its records and runs locally or in Docker.

Live website: [https://ciprotyper.onrender.com/](https://ciprotyper.onrender.com/)

Public source: [https://github.com/jisiasr-sclab/CiproTyper](https://github.com/jisiasr-sclab/CiproTyper)

Interactive API reference: [https://ciprotyper.onrender.com/docs](https://ciprotyper.onrender.com/docs)

## Components and their connections

![Components and their connections](docs/figures/architecture-components.png)

The browser sends requests to FastAPI. The sequence engine calls BLAST+ and reads the bundled references. The rule layer queries SQLite and evaluates the checkpoint explanation. Submission and curator actions update stored records; a private backup preserves the submission history.

| **Component**   | **Main files in the public layout**                     | **Role**                                                          |
|-----------------|---------------------------------------------------------|-------------------------------------------------------------------|
| Interface       | app/static/index.html, app.js, style.css, plotly.min.js | Pages, forms, batch orchestration, charts and reports             |
| API             | app/main.py                                             | Request validation, input handling, result assembly and endpoints |
| Sequence engine | app/septatype.py                                        | Target search, alignment, codon extraction and mismatch handling  |
| MLST            | app/mlst.py                                             | Representative search, allele lookup, fallback and ST assignment  |
| Reference rules | app/rules.py                                            | SQLite access, majority calls, browsing and curation              |
| Checkpoints     | app/grammar.py                                          | Residue table, RecN and qnr rules; hydrophobicity calculations    |
| Settings        | app/config.py                                           | Paths, supported species, limits and configurable thresholds      |
| External data   | app/bvbrc.py, scripts/fetch_bvbrc.py                    | BV-BRC retrieval and cached annotations                           |
| Persistence     | app/persist.py                                          | Submission backup and restore                                     |
| Seed builder    | scripts/build_db.py                                     | Rebuild the founding database from Table_S1.xlsx                  |

## Software requirements

The Dockerfile selects Python 3.12 and installs NCBI BLAST+ from the operating-system package repository. The supplied requirements.txt pins the Python packages below.

| **Package**                  | **Pinned version** |
|------------------------------|--------------------|
| FastAPI                      | 0.162.0            |
| Starlette                    | 1.10.0             |
| Uvicorn with standard extras | 0.54.0             |
| python-multipart             | 0.0.32             |
| Biopython                    | 1.88               |
| openpyxl                     | 3.1.5              |

## What happens during a sequence request

### Input and temporary storage

main.py accepts an uploaded FASTA file or pasted sequence. It checks size limits, decompresses gzip content when needed and prepares FASTA text. The form parser limit is raised above the paste limit so that the framework’s smaller default does not block bacterial genomes.

The analysis cache stores up to 32 derived results in memory, keyed by the input text hash, selected species and qnr overrides. Access is protected by a thread lock. Up to two BLAST analyses run concurrently in one process. A busy process returns HTTP 429 rather than adding another analysis. The browser runs batch items sequentially.

Temporary files are created for the input, BLAST database and query sequences and removed when processing finishes. Raw sequence files are not written into the submission tables or JSON backup. A cached derived analysis can remain in memory until eviction or restart.

### Target search and codon reading

septatype.py loads the selected species’ gyrA, parC and recN references. It creates a nucleotide BLAST database from the uploaded assembly and searches with blastn, an e-value limit of 1e-20, dust filtering disabled and at most 50 target sequences.

For each gene, the highest-bitscore hit meeting both detection thresholds is used: at least 90% nucleotide identity and 95% reference gene coverage. A detected hit below 92% identity adds a warning. The matched region is extended to cover the reference ends plus a 30-base flank and reverse-complemented where necessary.

Biopython aligns this region to the reference with a global PairwiseAligner: match 2, mismatch -3, gap opening -8, gap extension -1 and free end gaps. A target codon is read only if its three reference positions map to consecutive sequence bases. Gaps, ambiguous codons and stops are not turned into guessed amino acids.

## Seven locus MLST

CiproTyper reads local allele FASTA files and tab-separated ST profiles from the schemes distributed through Torsten Seemann’s mlst repository. It implements its own Python locate-then-lookup routine.

### Locate then look up

The program caches the scheme profiles and a sequence-to-allele dictionary. It selects up to four evenly spaced entries from each locus’s allele list, usually 28 sequences in total, and searches them against the assembly. The best-scoring hit locates a full-length sequence window. An exact dictionary match supplies the allele number.

A locus with a representative hit but no dictionary match enters a second search against that locus’s full allele set. A locus with no representative hit is marked missing without this fallback.

The fallback accepts an exact allele at at least 99.999% identity with the query aligned from position 1 through its full length. A nearest allele is marked ~ when identity and query coverage are both at least 90%. Seven exact allele calls need a matching profile before an ST is named.

| **MLST status**   | **Meaning**                                                                   |
|-------------------|-------------------------------------------------------------------------------|
| typed             | Seven exact alleles match a bundled ST profile                                |
| new_combination\* | Seven known alleles have no matching combination in the bundled profile table |
| novel_allele\*    | At least one non-exact (closest) allele                                       |
| incomplete        | At least one locus was not called                                             |
| error             | MLST processing failed                                                        |
| species_mismatch  | The application withheld results after a reference-consistency check          |

\* “Novel” and “new combination” are relative to the installed files. They are not confirmation that the allele or ST is absent from today’s external database.

## Chromosomal reference sequences

The supplied PROVENANCE.txt identifies these accessions.

| **Species**     | **gyrA**          | **parC**          | **recN**          |
|-----------------|-------------------|-------------------|-------------------|
| *E. coli*       | CP058222.1        | CP058222.1        | CP058222.1        |
| *S. sonnei*     | AAVEOC010000165.1 | AAVEOC010000011.1 | AAVEOC010000127.1 |
| *S. enterica*   | CP163542.1        | CP163542.1        | CP163542.1        |
| *K. pneumoniae* | CP089383.1        | CP089383.1        | CP089383.1        |

qnrB2 and qnrS1 use CP032523.1 sequences of 645 bp and 657 bp, respectively. The five target residues are numbered as GyrA 83 and 87, ParC 80 and 84, and RecN 346.

## Database and curation

| **Table**     | **Contents**                                                            |
|---------------|-------------------------------------------------------------------------|
| isolates      | Founding and approved community isolates, markers, metadata and calls   |
| septatypes    | Source-specific and pooled majority-rule counts                         |
| species_stats | Founding reference summaries and performance values                     |
| aa_properties | Amino acid names, properties and hydrophobicity values                  |
| submissions   | Derived submission results, metadata, private email, consent and status |
| audit_log     | Curator actions and decision details                                    |
| meta          | Seed build and application data-state metadata                          |

## Backups and privacy

The GitHub backup writes derived submission records to a private repository. The JSON backup contains submission metadata, including email, but not the raw genome sequence.

## Installation with Docker

### Linux, macOS, and GitHub Codespaces (Bash / POSIX shell)

Install Docker (or open the repository directly in GitHub Codespaces, where Docker is pre-installed). Run the following commands:

```bash
git clone https://github.com/jisiasr-sclab/CiproTyper.git
cd CiproTyper
docker build -t ciprotyper .
docker volume create ciprotyper-data
docker run --rm -p 8000:8000 \
  --mount source=ciprotyper-data,target=/var/lib/ciprotyper \
  -e DATA_DIR=/var/lib/ciprotyper \
  ciprotyper
```

Note for GitHub Codespaces: When launched from the repository, the terminal opens inside the repository root, so git clone and cd CiproTyper can be omitted. Codespaces automatically forwards port 8000 via the Ports tab.

### Windows (PowerShell or Command Prompt)

Install Docker Desktop for Windows (with the WSL 2 backend) and Git for Windows, start Docker Desktop, and run the same steps using a single-line docker run command (POSIX backslash line continuations are not supported in PowerShell):

```text
git clone https://github.com/jisiasr-sclab/CiproTyper.git
cd CiproTyper
docker build -t ciprotyper .
docker volume create ciprotyper-data
docker run --rm -p 8000:8000 --mount source=ciprotyper-data,target=/var/lib/ciprotyper -e DATA_DIR=/var/lib/ciprotyper ciprotyper
```

Open http://localhost:8000/ and http://localhost:8000/docs (or the forwarded port 8000 URL in GitHub Codespaces). The separate data volume holds the working database. Keeping it at /var/lib/ciprotyper leaves the baked seed at /srv/data/seed.db available for first startup and refresh.

For curator access, set ADMIN_TOKEN in your shell or hosting environment and add -e ADMIN_TOKEN to docker run.

## Running the organized public source without Docker

Use Python 3.12 (also verified on Python 3.11) and install NCBI BLAST+ so blastn and makeblastdb are on PATH. On Debian, Ubuntu, or GitHub Codespaces, install the operating-system package ncbi-blast+. On macOS, install via Homebrew (brew install blast); on Windows, install the official NCBI BLAST+ win64 installer.

### Linux and macOS (Bash / Zsh)

Run the following from the repository root (use python3 if python3.12 is not aliased):

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build_db.py
export BVBRC_CACHE_URL="file://$PWD/data/bvbrc_cache.json"
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### GitHub Codespaces (Bash)

Run the following from the repository root in the Codespaces terminal. Binding --host 0.0.0.0 allows Codespaces to forward port 8000 to your browser:

```bash
sudo apt-get update && sudo apt-get install -y ncbi-blast+
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build_db.py
export BVBRC_CACHE_URL="file://$PWD/data/bvbrc_cache.json"
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Windows (PowerShell)

Run the following from the repository root in PowerShell:

```powershell
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/build_db.py
$env:BVBRC_CACHE_URL = "file:///$((Get-Location).Path -replace '\\','/')/data/bvbrc_cache.json"
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

On first startup, the application creates the working database from the seed. Open http://127.0.0.1:8000/ and http://127.0.0.1:8000/docs (or the forwarded port 8000 URL in GitHub Codespaces).

## Configuration

Set environment variables before the service starts.

| **Variable**          | **Default**                | **Purpose**                                       |
|-----------------------|----------------------------|---------------------------------------------------|
| PORT                  | 8000 in Docker             | HTTP port                                         |
| DATA_DIR              | project data directory     | Writable database directory                       |
| DB_PATH               | DATA_DIR/septatype.db      | Working database file                             |
| SEED_DB               | project data/seed.db       | Founding seed file                                |
| REFS_DIR              | project refs directory     | Reference FASTA and profile files                 |
| MAX_UPLOAD_MB         | 60                         | Uploaded file limit                               |
| MAX_PASTE_MB          | 10                         | Pasted text limit                                 |
| BLAST_TIMEOUT_S       | 180                        | Timeout for each BLAST-related subprocess         |
| CP1_MIN_ID            | 90                         | Chromosomal identity gate                         |
| MLST_SPECIES_MIN_ID   | 90                         | Supporting MLST consistency threshold             |
| RATE_PREDICT_PER_HOUR | 0                          | Prediction rate limit; 0 disables this limit      |
| RATE_SUBMIT_PER_HOUR  | 20                         | Submission rate limit per address                 |
| ADMIN_TOKEN           | empty                      | Curator access disabled until configured          |
| ADMIN_MAX_FAILS       | 10                         | Failed tokens before temporary lockout            |
| ADMIN_LOCK_S          | 900                        | Lockout duration in seconds                       |
| REFRESH_DB_ON_START   | 1                          | Refresh founding data from a newer seed           |
| BVBRC_AUTOLOAD        | 1                          | Enable background BV-BRC annotation loading       |
| BVBRC_CACHE_URL       | source-defined remote URL  | Override with bundled cache URI for public layout |
| BACKUP_GITHUB_REPO    | unset                      | Private backup repository in owner/repo form      |
| BACKUP_GITHUB_TOKEN   | unset                      | Credential permitted to write that repository     |
| BACKUP_GITHUB_BRANCH  | unset                      | Optional branch override                          |
| BACKUP_GITHUB_PATH    | septatyper_backup.json     | Backup filename                                   |
| TABLE_S1              | project data/Table_S1.xlsx | Input workbook used by the seed builder           |

Two concurrent analysis slots and a 32-entry cache are constants in main.py, not environment settings. The genome-length cutoff is 1,000,000 bp. The browser’s batch limit is ten. Increasing an HTTP timeout does not change the per-subprocess BLAST timeout.

## API use

The current service exposes its request models through /docs and /openapi.json. Use those generated definitions for full field requirements.

| **Endpoint**                     | **Use**                                                  |
|----------------------------------|----------------------------------------------------------|
| GET /api/v1/meta                 | Species, sources, limits, counts and reference readiness |
| POST /api/v1/predict             | Uploaded or pasted sequence                              |
| POST /api/v1/predict/manual      | Residues and qnr statuses                                |
| POST /api/v1/predict/bvbrc       | One BV-BRC genome per request                            |
| GET /api/v1/isolates             | Filter and page through records                          |
| GET /api/v1/isolates/{genome_id} | One isolate                                              |
| GET /api/v1/rules                | Reference-majority rules                                 |
| GET /api/v1/grammar              | Checkpoint explanation                                   |
| GET /api/v1/download/{kind}      | Filtered CSV or JSON                                     |
| GET /api/v1/stats/accuracy       | Reference comparisons                                    |
| GET /api/v1/stats/geography      | Country summaries                                        |
| GET /api/v1/stats/septatypes     | Ciprotype frequencies                                    |
| GET /api/v1/stats/cutoff         | Explanatory hydrophobicity calculations                  |
| GET /api/v1/aminoacids           | Amino acid properties                                    |
| GET /api/v1/bvbrc/{genome_id}    | External genome-name lookup                              |
| GET /api/v1/bvbrc-status         | Background loading status                                |
| GET /api/v1/bvbrc-cache          | Export cached BV-BRC data                                |
| POST /api/v1/submissions         | Submit an isolate with consent                           |
| GET /api/v1/submissions/{job_id} | Public submission tracking                               |
| GET /api/v1/admin/queue          | Curator queue                                            |
| POST /api/v1/admin/decide        | Approve or reject                                        |
| GET /api/v1/admin/backup         | Export submission backup                                 |
| POST /api/v1/admin/restore       | Restore submission backup                                |
| GET /api/v1/admin/persist-status | Backup configuration status                              |
| POST /api/v1/admin/bvbrc/load    | Start background annotation loading                      |
| GET /healthz                     | Service and BLAST readiness                              |

The admin routes require the curator token. The browser implements batch prediction through repeated single-sample requests; there is no separate batch-analysis endpoint.

For example, send a local assembly to a local server:

```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -F species=ecoli -F habitat=ALL -F file=@assembly.fna
```

The JSON response distinguishes status, analysis, prediction and warnings. A successful HTTP response can still have species_mismatch or incomplete status and no phenotype. Scripts should check these fields rather than assuming that HTTP 200 means a prediction was made.

## Startup checks and common problems

After starting the service, open /healthz, /api/v1/meta and /docs. Confirm that BLAST and the references are available and that the founding data were loaded. Try a known example before running a large batch.

| **Symptom**                      | **What to check**                                              |
|----------------------------------|----------------------------------------------------------------|
| No ST but a phenotype is present | MLST status, assembly completeness and reference-data coverage |
| Species warning                  | Selected species, assembly identity and listed target matches  |
| HTTP 413                         | Upload, decompressed or pasted size                            |
| HTTP 429                         | Concurrent analyses, rate limit or curator lockout             |
| BLAST timeout                    | Input size and assembly content; retry one sample              |
| BV-BRC retrieval failure         | External service access and validity of the genome ID          |
| Missing references               | REFS_DIR and bundled FASTA/profile files                       |
| Database errors                  | Writable DATA_DIR, seed location and package layout            |

See the public repository for its licence and the respective data providers for their terms.  
Contact [jisiasr.sclab@gmail.com](mailto:jisiasr.sclab@gmail.com) for questions.
