# SFNVFG-path-search

Code and data for "Graded Parameter Support and Exact Path Search in Soft Fuzzy Number-Valued Fuzzy Graphs with Application to Transmission Networks"

**Authors:** Vidya M, V. Jude Annie Cynthia, Anthuvan Joseph Benjamin

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25349578.svg)](https://doi.org/10.5281/zenodo.25349578)

## Contents

```
code/      Python implementation and experiment scripts
data/      Input data (RTS-GMLC branch data, SciGRID-DE network data)
results/   Outputs of all experiments, tables and figures
```

## Requirements

- Python 3.10 or later
- `pandas`, `numpy`, `matplotlib`
- `pypsa` and `highspy`, only for `sg_lopf.py`

```
pip install pandas numpy matplotlib pypsa highspy
```

Several scripts use `signal.alarm` for time limits and therefore run on Linux or macOS.

## Usage

Run every script from inside the `code` folder. Inputs are read from `../data/` and outputs are written to `../results/`.

```
cd code
python verify.py
```

## Scripts and results

**Core modules**

| File | Content |
|---|---|
| `sfnvfg.py` | Fuzzy numbers, satisfaction degrees, lifted labels, Algorithm 1, complete enumeration, Theorem 7.7, compromise selection |
| `models.py` | Comparison models: FSG, FNVFG and IVFSG |
| `randgraph.py` | Random connected SFNVFGs with triangular memberships |
| `rts.py` | SFNVFG of the RTS-GMLC network |
| `scigrid.py` | SFNVFG of the SciGRID-DE network |

**Verification of exactness**

| Script | Output | Result |
|---|---|---|
| `verify.py` | `out_verify.json` | 360 instances: Algorithm 1 and Theorem 7.7 agree with enumeration |
| `verify2.py` | printed | 48 larger instances (up to 1807 paths); scalar-centre label order |
| `verify4.py` | printed | Control: incorrect label order gives 14 discrepancies in 90 instances |
| `verify_P.py` | printed | 72 instances for the parameter-wise system |

**RTS-GMLC benchmark network**

| Script | Output |
|---|---|
| `python allpairs.py <tau>` with `tau` in 0.3, 0.4, 0.5, 0.6, 0.7 | `out_allpairs_tau<tau>.json` |
| `focal.py` | `out_focal.json` |
| `infeas.py` | `out_infeas.json` |
| `python sens.py weights` | `out_weights.json` |
| `robust.py` | `out_robust.json` |
| `robust3.py` | `out_robust3.json` |
| `python summarise.py <tau>` | printed summary |
| `tables.py` | `tables.txt` |

**Scalability**

| Script | Output |
|---|---|
| `scale.py` | `out_scale.json` |
| `make_figs.py` | `fig_models.pdf`, `fig_scale.pdf` (and `.png`) |

**SciGRID-DE German transmission grid**

| Script | Output |
|---|---|
| `sg_lopf.py` | `data/scigrid/lines_p0.csv`, `data/scigrid/trafos_p0.csv` (hourly flows) |
| `sg_run.py` | `out_scigrid.json` |
| `sg_run100.py` | `out_scigrid100.json` |
| `sg_summary.py` | `out_scigrid_summary.json`, `out_scigrid_stats.json` |

## Order of execution

`infeas.py`, `summarise.py`, `tables.py` and `make_figs.py` read the outputs of `allpairs.py`, `focal.py`, `sens.py` and `scale.py`, and `sg_summary.py` reads the outputs of `sg_run.py` and `sg_run100.py`. The hourly flows produced by `sg_lopf.py` are already included in `data/scigrid/`, so the SciGRID study can be run without PyPSA.

## Data sources

- **RTS-GMLC**: `RTS_Data/SourceData/branch.csv` from https://github.com/GridMod/RTS-GMLC. Source: DOE/NREL/ALLIANCE.
- **SciGRID-DE**: CSV files from the PyPSA v0.25.0 example, https://github.com/PyPSA/PyPSA/tree/v0.25.0/examples/scigrid-de/scigrid-with-load-gen-trafos.

The input data are redistributed unchanged under the licenses of their original sources.

## License

The code is released under the MIT License. The input data keep the licenses of their original sources.

## Citation

If you use this code, please cite the article and the archived version:

```
Vidya M, V. Jude Annie Cynthia, Anthuvan Joseph Benjamin. Code and data for: Graded Parameter Support
and Exact Path Search in Soft Fuzzy Number-Valued Fuzzy Graphs with Application to Transmission
Networks. Zenodo, 2026. https://doi.org/10.5281/zenodo.25349578
```
