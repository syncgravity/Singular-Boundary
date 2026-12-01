# Dissertation and papers: what feeds the proof

Written 30 November 2026 from the Project PDF copies and the repository audits. Their bytes were not compared with the dissertation archive (`data/raw/session-2026-10-30/Sharpe_dissertation_v10.7.tar.gz`, Git LFS; see PF-I4 for archive-native hashes).

**None of these documents contains a Yang-Mills or gauge mass-gap theorem** (ledger SRC-SCOPE). They supply geometry, scalar graph spectra and proposals. The SU(2) model on this geometry is repository work, starting at PF-I11.

## Cite by title: the numbers do not match

| Project file | Cited inside the series as |
|---|---|
| `Sharpe_Paper2_Z5_Minkowski_Lapidus.pdf` | Paper 3 |
| `Sharpe_Paper3_J_Operator_Hidden_Domain.pdf` | Paper 4 |
| `Sharpe_Paper4_Conformal_Boundary_CC.pdf` | its figure files are named `fig_paper6_*`; the abstract covers material of the "failure bands" draft listed separately in the 8-draft archive |

The dissertation appendix and Paper 5 use further numberings. Repository audits written before 7 November use the file numbers above. The eight-draft script archive has its own numbering; use the [title-first crosswalk](../research/geometry/PF_I6_TITLE_FIRST_SOURCE_CROSSWALK_2026_11_07.md).

## What each source supplies and where it was tested

| Source | Supplies to the proof | Repository tests | Where it stands |
|---|---|---|---|
| Dissertation, *The Singular Boundary* (draft, 8 March 2026) | Z5 construction, C5 split, Im z2 = ict proposal, 34:55 double spiral | PF-G0, R3 prism incidence audit (31 Oct), handedness audit | No executable 34:55 assignment (HELIX-ARMS). Equal-time lattice problem (GEO-EQT) |
| Paper 1, spectral dimension flow | Pentagrid P3 graph, Fibonacci hopping | PF-I2, PF-I4, PF-I6 | Printed rules reconstructed; scalar spectra only |
| Paper 2 file, Z5 and Lapidus | z1, z2, coupled adjacency, zeta ratios | PF-I1, I3, I4, I9, I10; real-structure audit (11 Nov) | R(-1) and R(-1/2) reproduced on the recovered source operator (GEO-I9, GEO-I10; needs the private script). Torus quotient fails (GEO-QUOT). A real C5 Lorentz action is impossible (HELIX) |
| Paper 3 file, J-operator | Helical observers 3/13, 5/13, 8/13 | PF helical audits (7 Nov), real-structure audit | Kinematic sampling only (HELIX, HELIX-TRIAD). The real-structure audit also records that the printed pitch angles do not match arctan of the listed ratios |
| Paper 4 file, conformal boundary | Failure bands, determinant ratios, Dirac one-loop value | PF-I3, I4, I10; section 15 check (30 Nov) | Determinant ratios reproduced (GEO-I10). Degree statistics inconsistent (SRC-P4-DEGREE). Section 15 value wrong as printed (SRC-P4-ZETA). Band width differs from the Paper 3 file (about 0.098 R_W against 0.062 R_W) |
| Paper 5, Experiments A and B | Applications and experimental proposals | none found by text search | Not used by the proof; not audited |

## From geometry to a gauge theory

1. **Wilson theory on the accepted rhombi** (PF-I11): finite and gauge invariant, but as recorded the complexes collapse and face traces are independent (SU2-I11). The source rhombi alone give no interaction between faces.
2. **Added transverse coupling and gluing** (PF-I12 to I14): conditional finite constructions with reflection obstructions (SU2-I13).
3. **Clock and dynamics** (PF-I15): the source does not select a clock; auxiliary finite dynamics only (SU2-I15).
4. **PF-I16**: cumulant and interacting-vacuum estimates on this finite setting. This is the current frontier.
5. The **cubic and strip lane (R3-IR)** is a control. Its results do not transfer to the Z5 model without a bridge theorem.

## Corrections needed in the source texts

Confirmed by computation or by a repository proof: the real Lorentz C5 claim (HELIX); the compact torus quotient (GEO-QUOT); the degree statistics (SRC-P4-DEGREE); Paper 4 section 15 (SRC-P4-ZETA).

Noticed while reading and **not checked**: the dissertation appears to write the complex dimensions as 1 + i n pi / ln phi where the papers write 1 + 2 i n pi / ln phi (only the latter solves the Moran equation with u = 1/phi); Experiment A quotes 17.6% where other texts quote 16.7%; Experiment B quotes a spectral dimension of 1.997, which should be reconciled with the Paper 1 values.
