# Reproducibility and archive provenance

This repository retains all 68 original files in the supplied numerical archive without editing their bytes. The only additions are publication/reproducibility infrastructure (`reproduce.sh`, `verify_archive.py`, `.github/workflows/validate.yml`, checksum manifests and this note). No manuscript or `ref.bib` is included.

The directory layout follows the companion [Genuine-Multipartite-Steering](https://github.com/pritam-roy-99/Genuine-Multipartite-Steering) repository: a research README, pinned requirements, an executable reproduction entry point, original numerical scripts and notebooks, data, vector PDF figures and validation records.

## Environment

The original package states it was tested with Python 3.12.16 and its pinned numerical dependencies. Recommended setup:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash reproduce.sh --check
```

On Windows, activate `.venv\Scripts\activate` in PowerShell; the equivalent commands can be invoked directly without Bash (`python verify_archive.py --manifest-only`, `python validation/check_additional.py`, `python run_notebooks.py plots`).

## Reproduce by computational cost

| Command | Action |
|---|---|
| `bash reproduce.sh --check` | Fast archived data consistency checks, syntax and file integrity |
| `bash reproduce.sh --plots` | Rebuilds figures from included data (no large propagation sweeps) |
| `bash reproduce.sh --lossless` | Lossless and measurement-based Gaussian calculations |
| `bash reproduce.sh --direct-loss` | Direct-architecture distance sweeps; computationally expensive |
| `bash reproduce.sh --full` | Runs all numerical notebooks, potentially expensive |

Run `python validation/check_direct.py`, `python validation/check_gaussian.py`, and `python validation/check_direct_loss_cutoff.py` for the more extensive numerical sensitivity and physical consistency checks. See `AUDIT.md` for methods and scientific qualifications. Validation logs in `validation/` are preserved as original numerical records, not claimed as fresh CI executions.

## Byte-level verification

`ARCHIVE_SHA256SUMS.txt` gives the SHA-256 of every original member of the archive, and `ARCHIVE_GIT_BLOB_SHAS.txt` gives its expected Git blob object ID (for standard SHA-1 Git repositories). Any commit can be checked by cloning it and running

```bash
python verify_archive.py --manifest-only
```

With the original ZIP available, perform both path-set and byte-level checks:

```bash
python verify_archive.py --archive /path/to/Approximate_Encrypted_Cloning_GKP_Codes_and_Plots_All_Figures.zip
```

These tests establish **file integrity**, not a proof that finite-dimensional numerical truncations converge in the infinite-dimensional quantum model. See `README.md` and `AUDIT.md` for limitations.

## Figure provenance

The original eight-figure mapping and raw analysis are in `README.md`. Published PDFs reside under `figures/`, supplementary direct-loss PDFs under `additional_direct_loss/`; all are source-archive files, not rasterized or regenerated during packaging. Figures 1, 6 and 8 are schematics, not independently generated numerical plots.
