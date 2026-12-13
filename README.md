# Approximate Encrypted Cloning with GKP States

Numerical codes and figures for *Quantifying recovery and information leakage in approximate encrypted quantum cloning*.

## Run the codes

```bash
python -m pip install -r requirements.txt
python run_notebooks.py main
```

Alternatively, run the notebooks in numerical order (01–09).

## Notebooks

| Notebook | Purpose |
|---|---|
| [01](notebooks/01_Figure2a_recovery_fidelity.ipynb) | Fig. 2(a): recovery fidelity |
| [02](notebooks/02_Figure2b_concealment_error.ipynb) | Fig. 2(b): concealment error |
| [03](notebooks/03_Figure2c_coherent_information.ipynb) | Fig. 2(c): coherent information |
| [04](notebooks/04_Figure2_combined.ipynb) | Fig. 2: combined plot |
| [05](notebooks/05_Figure3_recovery_distance.ipynb) | Fig. 3: recovery fidelity versus distance |
| [06](notebooks/06_Figure4_concealment_distance.ipynb) | Fig. 4: concealment error versus distance |
| [07](notebooks/07_Figure5_coherent_information_distance.ipynb) | Fig. 5: coherent information versus distance |
| [08](notebooks/08_Figure3_and_Figure4_combined.ipynb) | Figs. 3–4: combined distance plots |
| [09](notebooks/09_Figure7_Gaussian_loss_and_Table1.ipynb) | Fig. 7 and Table I: Gaussian implementation |

## Other codes

- [Figure7_Gaussian_loss_and_Table1.py](code/Figure7_Gaussian_loss_and_Table1.py): Gaussian decoder and loss calculations.
- [plot_main.py](code/plot_main.py): Figure plotting.
- [Figure1_bare_qubit_vs_gkp.tex](code/Figure1_bare_qubit_vs_gkp.tex): Encoding schematic.
- [Figure8_heralded_architecture.tex](code/Figure8_heralded_architecture.tex): Heralded architecture schematic.
- [validation/](validation/): Numerical consistency and cutoff checks.

The numerical datasets are in [data/](data/) and [additional_direct_loss/](additional_direct_loss/). All PDF figures are in [figures/](figures/). Figure 6 is a supplied schematic.
