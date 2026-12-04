# CiproTyper user guide and tutorial

## What is CiproTyper?

Ciprofloxacin is an antibiotic that is used widely to treat infections caused by a large group of bacteria, primarily Enterobacterales. Some predominant members of Enterobacterales are *Escherichia coli*, *Salmonella enterica*, *Shigella* spp. (essentially an *E. coli* pathotype), and *Klebsiella pneumoniae*. Our recent work ([Ghosh et al., 2026](https://doi.org/10.1038/s41598-026-75690-y)) of 2,734 bacterial genomes representing these species has proposed a septatype scheme as a high-resolution marker associating resistance or susceptibility against ciprofloxacin. This 7-marker-scheme is based on presence/absence of specific mutations in 2 positions of *gyrA* (encoding the GyrA subunit of DNA gyrase), 2 positions of *parC* (encoding the ParC subunit of topoisomerase IV) and 1 position in *recN* (encoding recombination protein N), along with presence/absence of 2 plasmid-mediated quinolone resistance (PMQR) genes, *qnrB2* and *qnrS1*. This scheme leads to **CiproTyper**, which is a public resource database with a reference repository of 2,734 bacterial genomes from four species, 28 countries, 283 sequence types, and 64 different ciprotype combinations.

## What can CiproTyper do?

You can use CiproTyper in four ways.

1.  **Using the reference repository:** The user can filter the published pre-existing collection of 2,734 founding bacterial genomes in diverse comparative visualization modes, and assess our ciprotype-scheme resolution relative to computationally predicted information from [BV-BRC](https://www.bv-brc.org/) (wherever available), with reference to the known laboratory phenotype data.

2.  **Analyzing user’s genomes via web prediction server:** The user can submit own genome data or call [BV-BRC](https://www.bv-brc.org/) genomes, where CiproTyper reads assembled DNA sequences or BV-BRC genome IDs to extract the ciprotypes combinations of the submitted genomes, and also to detect multilocus sequence type (MLST)-based clonal groups, thereby predicting their ciprofloxacin profile along with the clonal backgrounds.

3.  **Submitting new data to the repository:** The user can deposit the prediction information of own isolates (which will be subject to a review and approval process by the database curator), thereby enriching the CiproTyper repository by new data and making it more useful by the biomedical community worldwide.

4.  **A programming interface (REST API at /api/v1).** People who write code can use it to run predictions, look up the reference rules, check the chemistry-based checkpoints, and download filtered data as CSV or JSON from their own scripts.

## What is in a ciprotype?

When a bacterial cell divides, two enzymes predominantly help control DNA twisting and separate tangled DNA strands:

- **DNA gyrase.** Its main drug-binding part is encoded by the ***gyrA*** gene.

- **Topoisomerase IV.** Its main drug-binding part is encoded by the ***parC*** gene.

Ciprofloxacin kills bacteria by locking onto these enzymes while they hold the DNA. This stops the DNA from being copied. To keep its grip, the drug uses a tiny bridge made of **water molecules and a positively charged magnesium ion** (Mg<sup>2+</sup>). Two amino acid positions in the QRDR of each enzyme hold this bridge in place:

1.  **GyrA-83 and ParC-80 (normally serine, S).** Serine has a water-loving **hydroxyl group (-OH)**. It forms a hydrogen bond with the water and magnesium bridge. If a mutation replaces serine for an oily (water-repelling) amino acid such as leucine (L), isoleucine (I), or phenylalanine (F), the -OH anchor is lost.

2.  **GyrA-87 (normally aspartate, D) and ParC-84 (normally glutamate, E).** These two are acidic and carry a **negative charge**, which attracts and holds the positive magnesium ion. If they change to uncharged amino acids such as asparagine (N), glycine (G), or valine (V), the bridge gets weaker.

These four positions do not work alone. They work together. For example, glutamate (E) at ParC-84 normally helps the drug bind when ParC-80 is serine (S). But if ParC-80 changes to oily isoleucine (I), the area around ParC-84 turns oily too, and the I-E pair acts as a resistant state.

Also, the **DNA repair protein RecN** affects how well a bacterium survives the drug. Ciprofloxacin can break both strands of the DNA, and RecN helps repair those breaks. At position 346, sensitive bacteria usually have the amino acid leucine (L), encoded by the codon ***cta***. Resistant bacteria may have one of two changes in this amino acid / codon position. They may change the amino acid to **phenylalanine (F)**, or their leucine (L) amino acid may be synonymously encoded by ***ctg*** codon instead of *cta*. Importantly, in Enterobacterales codon *ctg* has drastically higher usage preference over codon *cta* for encoding leucine, suggesting better codon optimization, thereby potentially leading to higher RecN production and aiding antibiotic escape properties of the organism.

Besides, presence of plasmid-mediated quinolone resistance (PMQR) genes, if expressed, can shield DNA gyrase and topoisomerase IV from ciprofloxacin, thereby conferring resistance. In our analysis, we detected the presence or absence of two PMQR genes, ***qnrB2*** and ***qnrS1***, to be used as markers for ciprofloxacin phenotype in Enterobacterales.  
The seven entries always appear in this order:

**GyrA 83 — GyrA 87 — ParC 80 — ParC 84 — RecN 346 — *qnrB2* — *qnrS1***

The first five entries are one-letter amino acid codes. The last two are 1 for detected or entered as present, and 0 for not detected or entered as absent. For example, **L-N-I-E-L-0-0** means leucine, asparagine, isoleucine, glutamate and leucine at the five positions, with neither *qnr* marker detected.

## How CiproTyper reads your sequence and checks quality

The program reads the selected references, checks the sequence matches, extracts the marker positions and attempts MLST typing. It then uses the matching reference isolates where possible. A previously unrepresented ciprotype shows result with the checkpoint rules. A missing target or unreadable codon can lead to an incomplete result or a limited checkpoint call (Figure 1).

![Prediction workflow for a complete DNA input](docs/figures/guide-figure-01.png)

**Figure 1.** Prediction workflow for a complete DNA input.

## Ways to enter a sample

Table 1 shows how to enter a sample.

| **Input mode** | **What to provide**                                                            |
|----------------|--------------------------------------------------------------------------------|
| Upload file    | Assembled nucleotide FASTA, optionally gzip-compressed; up to 10 MB per Predict file |
| Paste sequence | Nucleotide sequence or FASTA text; up to 10 MB by default                      |
| Batch          | Up to 10 assembly files, processed one after another                           |
| BV-BRC ID      | Up to 10 genome IDs, separated by spaces, commas or new lines                  |
| Enter residues | Five amino acids, two *qnr* statuses and an optional RecN codon                |

**Table 1.** Input options on the Predict page.  
  
For gene-only files, set *qnr* status yourself if you know it. A gene-only file normally does not contain enough information for seven-locus MLST.

The website compares your selected species with the BV-BRC record when you use genome IDs. If the BV-BRC genome id is wrong or entered against wrong species then the server stops the call. The API also supports automatic selection from BV-BRC metadata.

## Checks and limits

These values are the defaults in the supplied deployment code. (Table 2).

| **Check**                            | **Current rule**                                                                                        |
|--------------------------------------|---------------------------------------------------------------------------------------------------------|
| DNA content                          | At least 90% of sequence characters must be A, C, G, T                                                  |
| Uploaded size                        | 10 MB per Predict file; gzip-expanded content is checked against 40 MB by default                                                  |
| Pasted text                          | 10 MB                                                                                                   |
| Chromosomal target search            | At least 75% nucleotide identity; BLAST e-value at most 1e-20                                           |
| Warning on a detected target         | Identity below 90% or reference coverage below 90%                                                      |
| Genome-length reference-scheme check | At least 1,000,000 bp; available MLST identity results must contain no missing locus or locus below 90% |
| *qnrB2* and *qnrS1*                  | At least 80% identity and at least 90% reference coverage                                               |
| Named ST                             | Seven exact allele calls and a matching seven-locus profile                                             |
| Reference support warning            | Fewer than five matching isolates, or majority share below 80%                                          |

**Table 2.** Default sequence checks, thresholds and input limits

## How the phenotype is chosen

### Tier 1 uses matching reference isolates

The program first looks for the same species, isolation source and full seven-part ciprotype. If no source-specific match exists, it pools matching isolates of that species across sources and explains this in the result. The laboratory majority determines the call.

### Tier 2 uses three checkpoints

If the ciprotype has not been recorded for that species in our dataset, the program uses the following rules. These checkpoints are also shown alongside Tier 1 results, where they may agree with the reference-majority call.

**Checkpoint 1 - GyrA and ParC.** All four residues must fit one column in Table 3. All four in the resistant column give Resistant; all four in the susceptible column give Susceptible. If neither column contains all four, this checkpoint is inconclusive.

| **Amino Acid Position** | **Susceptible column** | **Resistant column** |
| --- | --- | --- |
| GyrA 83 | **S**, T, **Y**<br> Polar with -OH group | A, **L**, **I**, V, **F**, W, M, C, G<br> Hydrophobic |
| GyrA 87 | **D**, E, **N**, Q<br> Negatively Charged or its derivative | **D**, E, **N**, Q, S, **Y**, T, **G**, **A**, L, I, V, F, W, M, C<br> Negatively charged or uncharged |
| ParC 80 | **S**, T, Y<br> Polar with -OH group | G, A, L, **I**, V, F, W, M, C<br> Hydrophobic |
| ParC 84 | D, **E**<br> Negatively Charged | D, **E**, G, A, L, I, **V**, F, W, M, C<br> Negatively Charged or hydrophobic |

**Table 3.** Amino acid residues and their properties at the four positions in Checkpoint 1  
Residues observed in our dataset are marked in bold and remaining are possible residues based on physicochemical features of the observed one

The ParC S-K pair is a specific exception: S at ParC 80 and K at ParC 84 count together in the resistant column when the GyrA residues also fit that column. S alone is not treated as this exception. Hydrophobicity values may be displayed for explanation, but they do not decide the current checkpoint call.

**Checkpoint 2 - RecN.** Phenylalanine (F), or leucine (L) encoded by CTG, gives Resistant. L encoded by CTA gives Susceptible. Any other residue, another leucine codon, or an unknown codon makes this checkpoint inconclusive.

**Checkpoint 3 - *qnr*.** Detection or manual entry of either *qnrB2* or *qnrS1* gives Resistant. If neither is present, the checkpoint gives Susceptible.

For Tier 2, any evaluated resistant checkpoint produces Resistant. If none gives a resistant signal, the implementation produces Susceptible, even if another checkpoint is inconclusive. An inconclusive checkpoint should not be described as evidence of susceptibility.

### When a complete call is not possible

If detected *gyrA*, *parC* and *recN* or any of the MLST loci identity is below the threshold limit (less than 90%) of the selected species, the consistency check, produces “Please verify the species selected and resubmit.” No ST, phenotype or checkpoint result is reported.

## Reading and saving your results

Read the result badge together with the ciprotype, source of the call, warnings and reference support. Open the MLST section for allele details. A leading ~ marks a nearest-allele result rather than an exact assignment. A dash indicates that the locus was not called.

The ST breakdown describes the reference isolates sharing the ciprotype. A “your genome” label marks an ST shared with your input. Open the country and source breakdown to see where the reference support comes from.

For individual results, use Download CSV, Download JSON or Print or save as PDF. Batch results offer CSV and a printable report; selecting a row opens its individual result. Keep the input identifier, selected species and source with your exported result.

## Browse and Analyze

Browse filters the founding collection and approved community records by species, source, ST, country, ciprotype, laboratory phenotype, year range, genome ID or name. Download the filtered view as CSV or JSON. A BV-BRC genome ID opens the corresponding external record.

Laboratory phenotypes, BV-BRC computational calls and CiproTyper calls are separate fields. A star marks a record where CiproTyper agrees with the laboratory result and the available BV-BRC computational call does not.

Analyze shows the top 12 ciprotypes by isolation source and a geographic map with a country table. The map describes the records in this collection, not population prevalence or a representative surveillance sample.

## Submit and track an isolate

Open Submit, choose the species and source, and enter the required submitter name and contact email. Add the genome and any available country, collection year, laboratory phenotype, affiliation, publication and BV-BRC identifier. Read the consent notice before sending the submission.

Save the submission ID. Use it in Track your submission to see whether the record is in review, approved or rejected. A prediction on the Predict page alone does not submit an isolate to the repository.

New ciprotypes and disagreements with a supplied laboratory result shows “Needs review”; other records show “Pending”. Approved isolates become visible in Browse and Analyze and contribute to the reference rules. Rejecting a previously approved record removes its public contribution and rule vote; rejection does not erase the stored submission.

Temporary analysis files are removed after processing. The server may cache a derived analysis in memory. Submission metadata, contact email, derived results and decisions are retained; the email is not part of the public isolate listing. Private backups can contain submission emails. Contact jisiasr.sclab@gmail.com with the submission ID to request a correction or removal.

## Limitations

CiproTyper covers ciprofloxacin and the four listed species. It does not measure an MIC, examine every resistance mechanism or replace laboratory susceptibility testing.

Upload assembled nucleotide sequences. FASTQ reads must first be assembled. Fragmentation, ambiguous bases and missing loci can prevent a complete ciprotype or ST.

The *qnr* screen uses *qnrB2* and *qnrS1* references and the stated identity and coverage limits. It is not a complete screen of all *qnr* families or all resistance genes. Detection does not establish gene expression, and failure to detect a gene in a partial file does not establish absence from the organism.

### MLST reference coverage

If a good-quality submitted sequence does not match a known ST, two possible explanations are:

1.  Its ST may already be listed in PubMLST but have been assigned after 31 December 2024 due to changes to PubMLST’s data-access and redistribution terms.

2.  Its allele or seven-locus combination may be new and not yet represented in PubMLST.

The program uses local allele and profile files distributed through Torsten Seemann’s open-source mlst repository. It does not query the current PubMLST database during each prediction.

## If your result looks unexpected

Use Table 4 to choose the next step when a result or warning is unexpected.

| **Message or observation**                      | **What to do next**                                                                                                              |
|-------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------|
| Please verify the species selected and resubmit | Check the selected species and the assembly. Read the reported target identities; the warning does not identify another species. |
| No ST assigned                                  | Read the MLST status. Check missing loci and the reference-data limitations before claiming a new ST.                            |
| Incomplete ciprotype                            | Check target coverage, ambiguous bases and contig breaks.                                                                        |
| *qnr* not detected in a small file              | Supply a whole assembly or use a known manual *qnr* status.                                                                      |
| Few or mixed reference isolates                 | Interpret the majority call with its support warning.                                                                            |
| Batch seems slow                                | Let the current item finish; try that input alone if it fails. BV-BRC retrieval and unresolved MLST loci can take longer.        |
| Server busy or request limit reached            | Retry later, rather than starting several batches at once.                                                                       |

**Table 4.** Common messages and what to check next

## Tutorial

### 1. Using the reference repository

#### Example 1. Browse the reference collection

Open https://ciprotyper.onrender.com/ and select Browse and leave the filters at “All”. Inspect the genome ID, species and source, country, ciprotype and phenotype columns. Select a genome ID to open its BV-BRC record. Use Download CSV or Download JSON to save the current filtered view (Figure 2).

![Browse the reference collection](docs/figures/guide-figure-02.png)

**Figure 2.** Browse with all filters open

#### Example 2. Compare ciprotype frequencies

Open Analyze and select *Escherichia coli* in the ciprotype-frequency panel. Compare the bar lengths and the colours for stool and urine isolates. Hover over a bar to see the count (Figure 3).

![Compare ciprotype frequencies](docs/figures/guide-figure-03.png)

**Figure 3.** The 12 most frequent *E. coli* ciprotypes among 400 founding *E. coli* isolates. The longest bar is S-D-S-E-L-0-0

#### Example 3. Explore the country map

In Analyze, scroll to Where is it found. Keep species and phenotype at All and leave ST and ciprotype unrestricted. Hover over the USA, then compare the tooltip with the country table (Figure 4).

![Explore the country map](docs/figures/guide-figure-04.png)

**Figure 4.** Geographic distribution across all four species

These counts describe this reference collection. They should not be read as estimates of national prevalence.

### 2. Analyzing your genomes with the web prediction server

#### Example 4. Choose an input

Open Predict. Select the species that belongs to your sample and its isolation source, or keep Unknown / not specified. Choose Upload file, Paste sequence, Batch, BV-BRC ID or Enter residues (Figure 5).

![Choose an input](docs/figures/guide-figure-05.png)

**Figure 5.** Input fields on the Predict page for species, isolation source, file upload, pasted sequence and BV-BRC genome ID.

#### Example 5. Read a genome prediction

This example uses KP_USA43_URI_NITRO_SUS.txt, a 5.3 MB *Klebsiella pneumoniae* assembly. The selected source is Unknown / not specified. After choosing the matching species and uploading the file, click Predict phenotype (Figure 6).

![Read a genome prediction](docs/figures/guide-figure-06.png)

**Figure 6.** Genome prediction for KP_USA43_URI_NITRO_SUS.txt. The result is F-A-I-E-L-0-0, codon CTC at RecN-346, ST15 and Resistant. All 39 matching reference isolates are resistant: 36 are ST15, two are ST38

The reference counts describe isolates sharing the ciprotype.

#### Example 6. Read the checkpoint explanation

Scroll below the result in Example 5. F-A-I-E fits the resistant column of Checkpoint 1. The codon for leucine at RecN-346 is CTC, so Checkpoint 2 is inconclusive. Neither *qnr* marker was detected, so Checkpoint 3 gives Susceptible. Together, the checkpoints give Resistant (Figure 7).

![Read the checkpoint explanation](docs/figures/guide-figure-07.png)

**Figure 7.** Checkpoint results for the same ST15 *K. pneumoniae* assembly. The hydrophobicity panel is shown for comparison

The top-level call in Example 5 comes from the reference majority. The checkpoints provide a separate explanation that agrees in this example.

#### Example 7. Read a *qnr*-positive result

The following example is KP_USA55_URI_NITRO_SUS.txt, shown as 5.6 MB. Select *K. pneumoniae* and Unknown / not specified. The screenshot reports Y-D-S-E-L-1-0, RecN codon CTC and ST38 (Figure 8).

![Read a *qnr*-positive result](docs/figures/guide-figure-08.png)

**Figure 8.** Genome prediction for KP_USA55_URI_NITRO_SUS.txt. All five matching reference isolates are resistant: three are ST38 and two are ST15.

Y-D-S-E fits the susceptible column of Checkpoint 1, while the detected *qnrB* marker gives a resistant Checkpoint 3. CTC makes the RecN checkpoint inconclusive.

#### Example 8. Compare the two types of evidence

For Example 7, open Why Resistant. The four-residue panel shows Susceptible for Checkpoint 1. This is compatible with a Resistant combined grammar result because *qnrB2* is present (Figure 9).

![Compare the two types of evidence](docs/figures/guide-figure-09.png)

**Figure 9.** Checkpoint 1 for the *K. pneumoniae* assembly. The four highlighted residues (Y-D-S-E) fit the susceptible column

#### Example 9. Run a BV-BRC batch

Select *Salmonella enterica* subsp. I and keep Unknown / not specified as the source. Under BV-BRC ID, enter 108619.100, 108619.101 and 108619.84. Separate the IDs with commas or put each on a new line. Click Predict phenotype to process the three genomes (Figure 10).

![Run a BV-BRC batch](docs/figures/guide-figure-10.png)

**Figure 10.** Batch results for three *S. enterica* genomes. Each row shows S-D-S-E-L-0-0, ST45 and a Susceptible call

Select a row to open its full report. Download CSV saves the batch table; Print or save as PDF produces a printable report.

#### Example 10. Save an individual report

At the bottom of an individual prediction, use Download CSV or Download JSON to save structured results. Choose Print or save as PDF to open the browser print dialog, then select its PDF destination (Figure 11).

![Save an individual report](docs/figures/guide-figure-11.png)

**Figure 11.** The downloadable export features for the F-A-I-E-L-0-0 result

### 3. Submitting new data to the repository

#### Example 11. Prepare a community submission

Open Submit and enter your own sample details. The draft screen illustrates *E. coli*, Urine, country India, year 2026 and a laboratory result of Resistant. The name, affiliation and email are form examples. (Figure 12).

![Prepare a community submission](docs/figures/guide-figure-12.png)

**Figure 12.** An example *E. coli* urine isolate from India. The Submit form shows a collection year of 2026 and a laboratory phenotype of Resistant. The tracking panel is on the right.

After submission, save the submission ID and enter it in Track your submission.

#### Example 12. Read the consent notice

Select Submit for curation, read the notice and tick the agreement only if it applies to your submission. Confirm that the file contains no patient-identifying information and that you have permission to share the derived record (Figure 13).

![Read the consent notice](docs/figures/guide-figure-13.png)

**Figure 13.** The consent notice for submission.

The curator can approve or reject the record. Approval makes the isolate available in the collection and updates its rule contribution.

For technical setup, read [ARCHITECTURE.md](ARCHITECTURE.md) in the public repository.

Website: https://ciprotyper.onrender.com/

Public repository: https://github.com/jisiasr-sclab/CiproTyper

Contact: jisiasr.sclab@gmail.com
