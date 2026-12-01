# PF-I16: link-polymer expansion and the space-time tree bound

**Date:** 2026-11-29. **Author:** Claude, working with Spencer Sharpe.
**Review state:** written proof; identity and weight step tested exactly on random finite chains; no independent human or second-model review yet. Novelty relative to the cluster-expansion and weighted-dependency-graph literature has not been checked.
**Addresses:** equation (3.2) of `PF_I16_JOINT_SPACETIME_CLUSTER_TREE_OPEN_GATE_2026_11_13.md` (main at ccac423).

**Correction, 30 November:** this note was written before the 15-16 November branch records had been examined. Part of it was already known there. Read section 9 before citing it.

## 0. Results

Setting: finitely many independent stationary Markov links U_e with ||P_e(t) - Pi_e||_{L2(pi_e)} <= exp(-D t). Reversibility is not needed. Rows i = 1..m (m >= 2), each a bounded function A_i of the links in a finite set X_i, observed at time t_i. A_i need NOT be a product over links. I_e = {i : e in X_i}. G = support-overlap graph. w_ij = exp(-D|t_i - t_j|). M = max over spanning trees T of G of prod_{ij in T} w_ij.

If G is disconnected, kappa = 0. Otherwise |kappa(A_1(t_1),..,A_m(t_m))| <= K * prod ||A_i||_inf * M, with:

- **A (every fixed order).** K = K_m depends only on m: not on volume, number of links per row, or state space. For m = 4: K_4 <= 129000 for centred rows, 16 * 129000 in general.
- **B (all orders, bounded incidence).** If |X_i| <= d and every |I_e| <= k (k >= 2), then K = C(d,k)^m with C(d,k) = 2 * Bell(k)^(d/2) * sqrt(d(k-1)) * e^(1/e).

M is at most the sum over spanning trees, so (3.2) holds at every fixed order, in particular m = 4 with C_st < 38 (C_st < 19 for centred rows). **It is not proved with C_st exponential-uniform when |I_e| is unbounded.**

## 1. Projection expansion

Replace A_i by A_i - E A_i. This leaves kappa unchanged and at most doubles the norm. Order the labels by time (ties by label). For B a set of rows put M_B = E prod_{i in B} A_i(t_i). A *bond* (e,a,b) joins consecutive members a < b of I_e ∩ B.

M_B is an ordered product, in L2 of the product law, of multiplications by A_i and link semigroups. A semigroup on link e commutes with multiplication by any A_j with e not in X_j, so M_B has exactly one factor P_e(t_b - t_a) per bond, placed after A_a. (Before the first and after the last observer, stationarity removes it.) Write each factor as Pi_e + Q_e(t). Stationarity makes P_e preserve constants and mean-zero functions, so ||Q_e(t)|| <= exp(-D t).

Choosing the set F of bonds that take Q gives a term tau_B(F). By submultiplicativity,

    |tau_B(F)| <= prod ||A_i|| * prod_{(e,a,b) in F} exp(-D (t_b - t_a)).            (1.1)

No tensor or Peter-Weyl decomposition of A_i is used.

A maximal chain of F-bonds on one link is a *string* (e,R); R is a run of consecutive members of I_e ∩ B, |R| >= 2. Its bond weights telescope to exp(-D * (time span of R)).

## 2. Factorisation into polymers

tau_B(F) = sum_{F' in F} (-1)^{|F \ F'|} E_{F'}, where E_{F'} is the same expression with P_e on bonds in F' and Pi_e on all other bonds. E_{F'} is a genuine expectation: on each link, runs separated by a Pi are independent stationary chains.

Take the hypergraph on B whose hyperedges are the sets R. If no hyperedge joins B1 and B2 = B \ B1, then every E_{F'} factorises over B1 and B2, and so do the signs. Hence tau_B(F) is the product over connected components. An isolated row gives E A_i = 0.

A *polymer* gamma = (V,S): |V| >= 2; S strings, each a run of consecutive members of I_e ∩ V, disjoint on each link, connecting V. Put z(gamma) = tau_V(S). Polymers gamma, gamma' are *compatible* if V, V' are disjoint and, for every link e, no row of one lying in I_e falls inside the time-order interval of a string of the other on e. Compatibility is pairwise, and a string family for B is exactly a compatible family of polymers covering B. (Consecutive in I_e ∩ B means precisely that no row of another polymer lies inside the interval; overlapping intervals on one link force such a row.) Therefore

    M_B = sum over pairwise compatible polymer families whose vertex sets partition B of prod z(gamma).

This is a hard-core gas. With x_i^2 = 0, kappa is the coefficient of x_1...x_m in log sum_B M_B x^B, so

    kappa = sum over {gamma_1..gamma_n} with vertex sets partitioning [m] of phi(H) prod z(gamma_a),   (2.1)

where H joins two polymers when they are incompatible (interleaved on some link), and phi(H) = sum over connected spanning edge sets E of H of (-1)^|E|. In particular only connected H contributes.

## 3. Every surviving term carries one spanning tree of G

Fix a term of (2.1) and a spanning tree of H. Start with the union over all strings of the path through R in time order. Its components are the polymers' vertex sets.

For each tree edge of H choose a witness: a string s = (e,R) of one polymer and a row r of the other, with r in I_e inside the interval of s. The chain of s is a time-monotone path on rows of I_e. Replace the chain edge (a,b) straddling r by (a,r), (r,b). Then:

1. Both new edges lie in G, because a, r, b all observe the same link e.
2. The weight is unchanged: w_ar w_rb = w_ab since a < r < b in time order.
3. Connectivity is preserved (edge a-b becomes path a-r-b), and r's component is joined.
4. Several witnesses on one chain are inserted successively. A pair (s,r) occurs only once, since r belongs to one polymer and each pair of polymers is joined by at most one tree edge.

After all tree edges, the graph is connected on [m], lies in G, and has weight equal to the product of all string weights. All weights are at most 1, so deleting edges down to any spanning tree T cannot decrease the product. By (1.1), applied to each factor z(gamma_a) = tau_V(S),

    prod |z(gamma_a)| <= prod ||A_i - E A_i|| * M.                                   (3.1)

Hence |kappa| <= N * prod ||A_i - E A_i|| * M, where N = sum over admissible string families of |phi(H)|.

**Why the section 11 obstruction does not arise.** There the spatial witness and the temporal edge being split could come from unrelated link data, and the completion had to keep the exact time profile with a prescribed witness edge. Here incompatibility is defined link by link, so the witness always observes the link of the edge it splits. No decoder is needed for a maximum-tree bound.

## 4. Counting N

**Theorem A.** Rows seen on a link by one row only are integrated out (this does not raise the sup norm and creates no bonds). Links with the same I_e can be merged into one link: the product of such chains again has gap D. So at most 2^m - m - 1 links remain, and N is bounded in terms of m. For m = 4 there are 11 merged links. Adding links only adds families, so the all-11 case is worst; exact enumeration gives N_4 = 129000.

**Theorem B.** On each link F is determined by a set partition of I_e (blocks of size one carry no string), so there are at most Bell(k) choices, on at most dm/2 links with |I_e| >= 2. The tree-graph inequality gives |phi(H)| <= number of spanning trees of H <= prod over non-root polymers of deg_H. A polymer has deg_H <= d(k-1)|V|. There are n <= m/2 polymers and prod |V| <= e^(m/e). Multiply, and include 2^m from centring.

## 5. What this changes, and what it does not

- Fourth order (and each fixed order) of the reference path cumulant bound: proved here, pending review.
- The two "remaining obligations" of section 8.1 / 12.3: no elementary-tensor expansion is needed for fixed order or bounded incidence.
- PR #120 (incidence <= 3, centred elementary tensors, total support at most 8r): the two results overlap but neither contains the other as stated. B allows every fixed incidence bound k and arbitrary bounded rows, but requires |X_i| <= d for each row. #120's incidence-four signed resummation is not needed for B.
- `../audits/PF_I16_SUPPORT_TREE_MAXIMUM_BOUND_OBSTRUCTION_2026_11_14.md` records that a maximum-tree factor with only an exponential coefficient is false when arbitrarily many rows share a link (one reset-semigroup link). A and B are compatible with it: K_m and C(d,k) are allowed to grow with m and k. It rules out improving B to a constant independent of k in maximum-tree form.
- The continuous-time multi-cut maximal-correlation inequality is not used anywhere.
- It does **not** give the activity arithmetic of section 4. That needs q = 2 e C_st q_face < 1 with q_face < 0.049937, i.e. C_st below about 3.6, uniformly in m. K_4 is far larger, and C(8,k) is larger still.
- It does **not** cover Feynman-Kac sums, where one support may repeat arbitrarily often, so |I_e| is unbounded.
- It concerns the independent product reference process, not the dressed or interacting generator. The interacting vacuum, continuum limit and mass gap are untouched.

## 6. Check of the earlier three-observable proof (section 7 of the gate record)

Equations (7.1)-(7.5) were re-derived by hand and hold with constant 1 for centred rows; 2^3 in general. The case where the path centre is latest in time uses reversibility, which the product rotor process has.

## 7. Next gate: unbounded incidence

Need: |kappa| <= C^m * sum over spanning trees of G of prod w, uniform in |I_e|.

- If all rows have the same support, merging gives one link. The one-link cyclic bound of 15 November, 2^(m-2) times the spanning-tree sum (L2 gap only), then gives an exponential constant. It supersedes the (2e)^m m! bound, equation (12.8) of the gate record, cited in the first version of this note. Records of 15 November also cover complete overlap.
- For mixed supports, bounding (2.1) term by term over-counts: with several links shared by all rows, string families multiply independently on each link, roughly (m!)^(number of merged links). A proof must resum links before taking absolute values, or inject (F, tree of H) into (spanning tree of G, decoration with C^m fibres). Section 3 supplies the tree; the open part is the fibre count, which is where the record's port decoration (section 7 of the projection record) may extend, with edges labelled by their link.
- Smallest test case: two merged links with supports {a}, {b}, {a,b}, each repeated n times; find the growth of the best constant in n.

## 8. Reproduce

`python3 research/verification/verify_pf_i16_link_polymer_tree_bound.py` (numpy, scipy; about 40 s).
Recorded 2026-11-29: identity (2.1) against the directly computed cumulant on 206 random instances (m = 2..6; non-reversible 2- and 3-state links; non-tensor rows), max absolute error 2.8e-17; relative error <= 5.1e-14 on a further 90 instances with |kappa| > 1e-8. Negative control: dropping all multi-polymer terms breaks 81 of those 90. In every enumerated term of the 206, the section 3 graph was checked to lie in G, be connected and keep the weight, and (3.1) held. These are tests, not the proof. N_4 is an exact enumeration.

## 9. Relation to earlier branch records (added 30 November)

Files are `research/audits/PF_I16_<name>.md` on branch `research/pf-i16-parent-fiber-exchange-2026-11-23` at `1895c346` unless they are also on `main`.

- `GLOBAL_OCCURRENCE_REGENERATION_TREE_2026_11_16`: a tree bound at every fixed order, independent of how often links repeat, under a linkwise Doeblin envelope, with a constant growing faster than exponentially in the order. It already gave the fixed-order content of result A. Result A differs in assuming only an L2 gap, in having a constant independent of support size, in the maximum-tree form and in the explicit K_4.
- `PROJECTIVE_MULTITIME_SUPERROW_CUMULANT_TREE_2026_11_15`: for monomial multi-time rows with bounded slot incidence (and absolutely convergent projective expansions), L2 gap only, constant (D!)^(m/D). It largely precedes result B, and for monomial rows its constant is far better than C(d,k). Result B differs in treating arbitrary bounded single-time rows without a projective expansion.
- The first version of section 7 did not account for these records or for the obstructions of 15-16 November; see ledger row CUM-DEADENDS.
