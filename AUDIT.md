# Audit history and restoration note

This report records the audit against the five-figure third revision. The three independently reproduced direct-loss plots were subsequently restored as Figures 3–5 in the eight-figure manuscript. Gaussian Figures 3–4 and heralded Figure 5 are now Figures 6–8. Numerical values and checks below are unchanged; references to “current manuscript” in the historical audit refer to the earlier five-figure version. See README for final mapping. The manuscript now describes the lossless Gram implementation and direct loss Fock settings.

# Numerical audit

Reference: latest supplied PDF and byte-identical LaTeX source in the third-revision ZIP. Current Figures 2 and 4, Section VI F and Section VII F respectively, are the numerical figures. Figures 1, 3 and 5 are schematic.

## Direct GKP lossless results (Figure 2)

The full 21-point sweeps for all three m values in notebooks 01, 02 and 03 ran without errors. Every printed numerical result agreed exactly at the displayed precision with the saved notebook logs.

At Δ = 0.20:

| m | Recovery fidelity | Concealment midpoint | Coherent information (bits) | Recovery-based lower bound (bits) |
|---|---:|---:|---:|---:|
| 2 | 0.9660306687 | 0.0125425278 | 0.7861693315 | 0.7322369178 |
| 3 | 0.9422451689 | 0.01620845 | 0.6521856549 | 0.5899935590 |
| 4 | 0.9167472480 | 0.01944757 | 0.5243675441 | 0.4545094867 |

At Δ = 0.30 the coherent information for m = 2, 3, 4 is 0.37026959, 0.09351075 and -0.12093867 bits, agreeing with the manuscript's rounded values. The two independent recovery calculations agree to 2.74e-11 over the full 63 operating points; the smallest Ic - Lc is 0.006657588 bits. The maximum gap in the concealment witness intervals is 1.86e-5.

The regenerated Figure 2 matches the three curves of the supplied raster visually and numerically. All visible plotted markers are consistent with the recomputed values within the raster resolution; closely overlapping markers near Δ = 0.10 cannot individually be read from the image. The combined PDF explicitly uses the 11 samples stated in the manuscript. The source notebook had 21 sample points and marked every second point; the complete grid is preserved in the CSV and NPZ data.

The old notebook 04 contained a stale output error caused by treating the string 'pdf' as an iterable of extensions. The present code uses valid PDF output and does not reproduce the obsolete error. Notebooks 04 and 08 duplicate the computational cells of other notebooks; in the revised package their plotting cells consume the regenerated arrays instead of rerunning identical numerical calculations. Both plotting paths have been executed.

## Gaussian construction (Figure 4 and Table I)

The original notebook collection did not include the Gaussian calculation. An independent implementation of Appendix C was written and run. It computes the parity-resolved Choi matrices from finite-energy wavefunction Weyl matrix elements, groups the decoder frames using the exact logical Clifford transformation, and evaluates the physical output in the Gram span of the four displaced embedded code spaces.

All 9 Table I entries agree to the reported four decimals. All 72 GKP points in the Figure 4 PDF-extracted coordinate reference agree with the independent calculation within 1.40e-7 (fidelity) and 5.35e-7 (coherent information). The extracted coordinates are comparison evidence only, never input to the new numerical figures.

| Quantity (m=2, Δ=0.20) | Independent result |
|---|---:|
| Lossless fidelity | 0.939965760263 |
| Lossless coherent information | 0.998748753759 |
| 2 km signal-only loss: F, Ic | 0.926655837886, 0.877436675097 |
| 2 km key-only loss: F, Ic | 0.913581901947, 0.772718250805 |
| 2 km joint loss: F, Ic | 0.900739812580, 0.683245074238 |
| 2 km joint loss with amplification: F, Ic | 0.851759107918, 0.401777247983 |
| 5 km joint loss Ic | -0.686371752489 |
| 2 km dual-rail fidelity | 0.818933181272 |

At Δ=0.30, the virtual logical correction fidelity 0.975333413782 and the parity flag witness interval [1.174655148675e-7, 1.174655148814e-7] reproduce the manuscript. The explicit sum over 256 branches for m=2 agrees with the grouped computation to 5.56e-17 per element. Increasing the Fourier cutoff 61 to 81 and changing the receiver from first to last produces differences at most 1.84e-14 at the checked lossless and 2 km points for Δ = 0.10, 0.20, 0.30. These are numerical sensitivity checks, not certified truncation bounds.

The dual-rail crossover brackets in the manuscript are correct. For m=2 the first crossing is between 0.5 and 1 km; for m=3 and 4 it is between 0.1 and 0.5 km. At 5 km dual rail again exceeds the GKP pure-loss fidelities. The regenerated top-panel axis is labelled 'Worst-case recovery fidelity', and a legend identifies the analytic benchmark.

## Important manuscript correction

The present Appendix B states the lossless entropy sweep used a finite Fock basis with cutoffs 1152, 1024, 640 and 384. **Notebook 03 instead constructs the full recovered Choi operator in an orthonormal displacement Gram span without a Fock cutoff.** At the independently checked zero-distance points Δ = 0.10, 0.20 and 0.30, the two techniques agree within 9.31e-7 bits for coherent information and to the reported manuscript precision; they are not the same implementation.

The actual notebook parameters are:
- Notebook 01: lattice L=40, encoder Bessel K=10, correction Bessel N=18.
- Notebook 02: lattice L=40, encoder K=10, Gram eigenvalue threshold 1e-12.
- Notebook 03: lattice L=40, encoder K=8, correction N=18, Gram eigenvalue threshold 1e-12. Checks the full Choi reference marginal, clips tiny negative entropy eigenvalues, and checks Ic >= Lc.

Independent selected-point checks at Δ = 0.10, 0.20, 0.30 and m=2,3,4 found a maximum fidelity change 4.93e-10 when using L=32, K=8, N=14 in notebook 01 and maximum concealment midpoint change 4.64e-13 when tightening the Gram cutoff from 1e-12 to 1e-14 in notebook 02. Those tests do not establish an infinite-dimensional error certificate.

Suggested revision to Appendix B (replace the inconsistent numerical-method paragraphs):

> For the lossless fidelity and concealment calculations the lattice cutoff is 40 and the encoder Bessel cutoff is 10; the fidelity calculation retains correction harmonics up to 18. For concealment, an orthonormal representation of the displaced code states is obtained from their Gram matrix, omitting Gram eigenvalues at or below 10^-12. We evaluate the full lossless recovered Choi state for coherent information in the same displacement-span representation, using lattice cutoff 40, encoder cutoff 8 and correction cutoff 18, with Gram eigenvalue threshold 10^-12. Its reference marginal is checked before evaluating coherent information. Numerical comparisons with different cutoffs assess truncation sensitivity but do not provide rigorous infinite-dimensional error certificates.

The original Fock-basis settings are relevant to the additional loss investigations, not to the code generating current Figure 2(c). No manuscript text has been modified in this audit.

## Figure file names

For the current LaTeX source, change the four existing includegraphics paths as appropriate:

- bare_qubit_vs_gkp.pdf -> Figure1_bare_qubit_vs_gkp.pdf
- gkp-figure-preview.png -> Figure2_GKP_performance.pdf
- gaussian_architecture_clean.pdf -> Figure3_Gaussian_architecture.pdf
- gaussian_loss_comparison.pdf -> Figure4_Gaussian_loss_comparison.pdf

Figure 5 remains an in-source TikZ diagram; a labelled vector PDF extract and the TikZ code are provided separately. A fresh stand-alone compilation was attempted but the environment lacked the LaTeX format file, so Figure 5 was extracted directly from the PDF.


## Additional direct-loss notebooks 05–08

The complete direct loss recovery and concealment sweeps were recomputed at Δ=0.10 and 0.20, distances 0–0.5 km in 0.05-km steps. The printed outputs of notebooks 05 and 06 exactly reproduce the supplied saved notebook outputs.

The original notebook 07 contained only four saved numerical lines, not a complete sweep. To avoid unnecessary repeated work, the two Δ slices of its same computational functions were calculated independently and merged on the original grid. All 198 full-channel operating points now execute through the Choi marginal, positivity and coherent-information-bound checks. The fidelity computed by notebook 07 agrees with notebook 05 at every point to a maximum absolute difference of 5.89e-15. The smallest directly evaluated Ic minus Lc is 0.000556498 bits. All 66 matched-concealment witness intervals are ordered and the midpoint is nonincreasing under signal loss at sampled distances; the largest interval width is 5.85e-10. Key-only loss correctly leaves signal-only concealment unchanged.

The regenerated full-channel coherent-information PDF and CSV, along with the comparison PDFs of notebook 08, are in additional_direct_loss/. These data are from the older direct physical decoder and are not claimed to be manuscript Figures 2, 3 or 4. No direct-construction attenuation claim was restored to the manuscript.

## Scope of verification

Every supplied numerical notebook's computational pathway is represented in the audit. Duplicate calculations in notebooks 04 and 08 use the verified arrays from the corresponding independent notebooks. The code that generates the main figures passes the stated finite-model checks. This is not a rigorous infinite-dimensional truncation certification, and it does not independently rederive the Appendix D finite-cutoff operating point, for which no source notebook was supplied.
