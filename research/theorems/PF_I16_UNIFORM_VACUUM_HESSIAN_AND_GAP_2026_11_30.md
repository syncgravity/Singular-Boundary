# PF-I16: uniform vacuum Hessian bound and spectral gap at small magnetic coupling

**Date:** 2026-11-30. **Author:** Claude, working with Spencer Sharpe.
**Review state:** written proof with numerical tests of its inequalities, and one adversarial review by a separate AI agent that did not read the test script. It found no fatal error in items 1-4 and one false side claim (an exact value of A(p_f)), corrected here together with its wording points. No human review.
**Scope:** fixed finite SU(2) complexes, small magnetic-to-electric ratio. **Not** a continuum result; see section 6.
**Novelty:** none claimed. A volume-uniform gap at strong coupling is classical for lattice gauge theory (Osterwalder and Seiler, 1978, Euclidean, hypercubic) and for weakly perturbed product ground states (for example Yarotsky). The method (a fixed point for the logarithm of the ground state, then Bakry-Emery) follows Kirkwood and Thomas (1983) and the repository's own dressing program. What this note adds to the repository is a self-contained proof on arbitrary finite complexes, with explicit constants, that does not rely on translation invariance or on an unaudited citation.

## 0. Statement

E is a finite set of links, U_e in SU(2). C_e = -sum_{k=1}^3 X_{ek}^2 is the Casimir, normalised so that spin j has eigenvalue c_j = j(j+1). Let

    H = sum_e a_e C_e - V,   a_e >= a > 0,

where V is a real finite Peter-Weyl series on SU(2)^E with zero Haar mean. Write f = sum_J f_J, where J = (j_e) lists the spins, supp J = {e : j_e != 0}, and w(J) = sum_e a_e c_{j_e}. Let A(f_J) = d_J ||F_J||_1 be the Fourier-algebra norm, where f_J(U) = d_J Tr(F_J pi_J(U)) and ||.||_1 is the trace norm. Define

    s = max_e sum_{J: e in supp J} A(V_J).

**Theorem.** If s <= 3a/32, then:

1. the ground state of H is Omega = const * exp(S), where S is the solution described in section 2, and
       ||S|| := max_e sum_{J: e in supp J} w(J) A(S_J)  <=  R = (3a/16) (1 - sqrt(1 - 32 s/(3a))) <= 2s;
2. at every configuration, and for every tangent vector v = (v_e),
       |Hess S (v,v)| <= R * sum_e |v_e|^2 / a_e;
3. with rho = a/2 - 2R (so rho >= a/8) and nu = Omega^2 dHaar, for all smooth F:
       Var_nu(F) <= (1/rho) sum_e a_e int |grad_e F|^2 dnu;
4. spec(H - E_0) is contained in {0} union [rho, infinity), with E_0 simple.

No constant depends on the number of links, on the number of faces, on how many J contain a link, or on any lattice or translation structure. All dependence on the complex enters through s.

**Wilson faces.** Take V = sum_f b_f p_f, p_f = (1/2) Tr U_f, where U_f is a product of r_f >= 2 distinct links, each with either orientation. Then A(p_f) <= 2^{r_f - 1}, with equality when all orientations agree. More precisely, if the orientation changes 2m times around the loop then A(p_f) = 2^{r_f - 1 - m} (proved in section 1; the verifier also checks it numerically). So in all cases

    s <= max_e sum_{f containing e} |b_f| 2^{r_f - 1 - m_f},     where m_f >= 0.

**Coordinate rhombi.** Orient every link along its lattice direction. Each rhombus then reads U U U^-1 U^-1, so m = 1 and A(p_f) = 4. (Replacing U_e by its inverse is a unitary equivalence that preserves C_e, so the orientation convention does not change the spectrum, although it can change the bound s.) With each link in at most D faces and |b_f| <= b: s <= 4 D b, and the hypothesis holds if **b/a <= 3/(128 D)**. The orientation-independent bound A <= 8 gives 3/(256 D).

| Setting | D | Sufficient condition |
|---|---:|---|
| Accepted Z5 rhombus complexes (bound d_e <= 8, PF-I16.A) | 8 | b/a <= 3/1024 (about 1/341) |
| Cubic lattice, 3 spatial dimensions | 4 | b/a <= 3/512 (about 1/171) |
| Planar rhombus (Penrose) tiling patches, each link in at most 2 faces | 2 | b/a <= 3/256 (about 1/85) |

At b/a = 1/50000, the threshold used elsewhere in PF-I16, with D = 8: s <= 0.00064 a, R < 0.000642 a, rho > 0.4987 a.

## 1. Four facts about the norm

(a) sup |f_J| <= A(f_J).
(b) Fourier-algebra property: sum_L A((f_J g_K)_L) <= A(f_J) A(g_K).
(c) X_{ek} acts on the coefficient by multiplication with d pi_J(X_{ek}), of operator norm j_e. Hence A(X_{ek} f_J) <= j_e A(f_J). It preserves J.
(d) Elementary: for j >= 1/2, j <= (2/3) c_j. Also j^2 <= c_j.

For p_f: p_f(U) = Tr(M pi(U)), where pi is the tensor product of r_f spin-1/2 representations. It is an irreducible representation of SU(2)^{r_f} of dimension 2^{r_f}. (An inverted link needs no separate representation, since U^-1 is a linear function of the entries of the conjugate of U, which is equivalent to U.) By Schur orthogonality ||M||_2^2 = 2^{r_f} int |p_f|^2. Because the links are distinct, U_f is Haar distributed, so int p_f^2 = 1/4. Hence A(p_f) = ||M||_1 <= 2^{r_f/2} ||M||_2 = 2^{r_f - 1}. When all orientations agree, M is 1/2 times a cyclic permutation and equality holds.

Exact value. Replace each inverted U_e by conj(U_e). This is conjugation by a fixed unitary on one tensor factor, so it keeps ||M||_1. Now f = (1/2) times one contraction of indices around the loop, and M is read off by seeing how each of the 2r matrix indices (one row and one column per link) is paired. Each pairing joins two neighbouring links in the loop. If their orientations agree, it joins a row index to a column index: an identity between two copies of C^2, with trace norm 2. If they disagree, it joins two row indices or two column indices: the vector sum_a |aa> or its dual, with norm sqrt(2).

- With m = 0, all r pairings are identities. M is 1/2 times a permutation unitary on (C^2)^{tensor r}, so ||M||_1 = 2^{r-1}.
- With m >= 1, there are r - 2m identities, m paired-row vectors and m paired-column vectors. Up to a reordering of tensor factors, M is 1/2 times the tensor product of the identities with a rank-one map of norm (sqrt 2)^m (sqrt 2)^m. Trace norms multiply over tensor products, so ||M||_1 = (1/2) 2^{r-2m} 2^m = 2^{r-1-m}.

For a coordinate rhombus (r = 4, m = 1) this gives A(p_f) = 4.

## 2. The ground-state equation as a contraction

Let K = sum_e a_e C_e (so K = w(J) on the J component), Q the projection that removes the Haar mean, and

    Gamma(S,T) = sum_e a_e sum_k (X_{ek} S)(X_{ek} T).

For Omega = exp(S) one has H Omega = E Omega exactly when K S = V + Gamma(S,S) + E. So we solve

    S = S_1 + B(S,S),   S_1 = K^{-1} V,   B(S,T) = K^{-1} Q Gamma(S,T).

Let Banach space Bsp be the real mean-zero series with ||S|| finite. By the definition of the norm, ||S_1|| = s.

**Lemma.** ||B(S,T)|| <= M ||S|| ||T|| with M = 8/(3a).

*Proof.* The factor w(L) in the norm cancels K^{-1}. So for a fixed link x we must bound the sum, over L containing x, of A(Gamma(S,T)_L). Components of a product S_J T_K are supported in supp J union supp K, and only links e in both supports contribute to Gamma. By (b) and (c), summing over the three k,

    sum_{L contains x} A(Gamma(S_J,T_K)_L) <= 1[x in supp J or supp K] * sum_e a_e 3 j_e k_e A(S_J) A(T_K).

Take first the pairs with x in supp J. For a fixed link e, by (d),
    sum_{K: e in supp K} a_e k_e A(T_K) <= (2/3) sum_K w(K) A(T_K) <= (2/3) ||T||.
So these pairs contribute at most
    sum_{J contains x} A(S_J) sum_{e in J} 3 j_e (2/3)||T|| = 2 ||T|| sum_{J contains x} A(S_J) sum_{e in J} j_e.
By (d), sum_e j_e <= (2/3) sum_e c_{j_e} <= (2/(3a)) w(J). The contribution is therefore at most (4/(3a)) ||S|| ||T||. The pairs with x in supp K give the same bound. QED

**Solving.** Put F(S) = S_1 + B(S,S). If 4 M s < 1, let R = (1 - sqrt(1 - 4Ms))/(2M), so R = s + M R^2. F maps the closed ball of radius R into itself, and is a contraction there with constant 2MR < 1. So there is a unique fixed point in the ball. For 4Ms = 1, take the limit of the iterates started at 0: their norms are bounded by the increasing sequence r_{n+1} = s + M r_n^2 -> R, and consecutive differences are bounded by r_{n+1} - r_n, which is summable. The condition 4Ms <= 1 reads s <= 3a/32. S is real because V is real and Gamma preserves reality.

**It is the ground state.** On the finite graph, finiteness of ||S|| and (a), (c), (d) show that S and its derivatives up to second order converge uniformly. So S is C^2 and satisfies K S = Q[V + Gamma(S,S)] classically. Hence H exp(S) = E_0 exp(S) with E_0 = -int Gamma(S,S) dHaar (V has mean zero). exp(S) is a positive eigenfunction of a Schrodinger operator with bounded smooth potential on a compact connected manifold, so it is the simple ground state; elliptic regularity makes it smooth.

## 3. Hessian bound

Geodesics of the product of bi-invariant metrics are one-parameter subgroups. So for v = (v_{ek}) and Y = sum v_{ek} X_{ek} with constant coefficients, Hess f (v,v) = Y^2 f. On the J component, d pi_J(Y) is a sum over links of commuting spin operators, of norm at most sum_e j_e |v_e|. With (a),

    |Y^2 S_J| <= (sum_{e in J} j_e |v_e|)^2 A(S_J).

By Cauchy-Schwarz and j_e^2 <= c_{j_e},

    (sum j_e |v_e|)^2 <= (sum_{e in J} a_e j_e^2) (sum_{e in J} |v_e|^2/a_e) <= w(J) sum_{e in J} |v_e|^2/a_e.

Sum over J and exchange the sums:

    |Hess S (v,v)| <= sum_e (|v_e|^2/a_e) sum_{J contains e} w(J) A(S_J) <= ||S|| sum_e |v_e|^2/a_e.  QED

## 4. Gap

Let g = sum_e g_e / a_e, where g_e makes X_{e1}, X_{e2}, X_{e3} orthonormal (a three-sphere of radius 2, with Ric = (1/2) g_e). Ricci curvature does not change under a constant rescaling of a factor, so Ric = sum_e (a_e/2)(g_e/a_e) >= (a/2) g. The Laplacian of g is sum_e a_e sum_k X_{ek}^2, and its gradient pairing is Gamma. Put

    L = Laplacian_g + 2 Gamma(S, .).

L is symmetric in L^2(nu), where nu is proportional to exp(2S) dHaar, and for smooth F

    H (exp(S) F) = exp(S) (E_0 F - L F).

So H - E_0 is unitarily equivalent to -L. By section 3, Hess(2S) <= 2R g, so Ric - Hess(2S) >= (a/2 - 2R) g = rho g. The Bakry-Emery criterion on a compact manifold gives the Poincare inequality with constant 1/rho and gap(-L) >= rho. In the contraction range R <= 1/(2M) = 3a/16, so rho >= a/2 - 3a/8 = a/8. QED

At V = 0 this gives a/2, while the true free gap on the full space is (3/4) min_e a_e: the curvature method is not sharp. (The free gap in the gauge-invariant sector can be much larger.)

## 5. Consequences

- **Gauge-invariant sector.** If V is gauge invariant, so is the simple positive ground state. H commutes with the vertex action, so the gap on the invariant subspace is at least rho.
- **Temporal decay in the true interacting vacuum.** For multiplication by a bounded function A, with Omega normalised in L^2 so that nu is a probability measure, and Q the projection off Omega: <Q A Omega, exp(-t(H - E_0)) Q A Omega> <= exp(-rho t) Var_nu(A), for every t >= 0, uniformly in the complex.
- **PF-I16 target.** The PF-I16 ground-state spectral bridge identifies the uniform gap of this Hamiltonian with a volume-uniform Poincare inequality for the true interacting measure, with the same Dirichlet form. Item 3 gives that inequality in the stated range.
- **R3-IR stability criterion (2 November).** That criterion asks for a Hessian bound on the correction to a single-face reference, with particular constants and along an interpolation. Item 2 bounds the Hessian of the whole vacuum logarithm directly at small b/a and so reaches a gap without that reference. It does **not** verify the criterion as stated.
- **Path-cumulant and Hall programs.** Neither equation (3.2), unbounded-incidence cumulant bounds (CUM-GINC) nor any Hall inequality is used. For *this* fixed-scale gap they are not needed. This note says nothing about whether they are true, and it does not give higher-order multi-time cumulant bounds.
- **R3-IR-020 (Penrose weak-magnetic gap).** That claim had been waiting on review of Yarotsky's 2004 paper. For finite patches with uniform a and small b, items 1-4 give a volume-uniform gap without using that paper (D = 2 row above). They give no infinite-volume operator or boundary statement, and they do not review the paper.

## 6. What this does not do

- **No continuum limit.** The hypothesis bounds b/a from above. In lattice gauge theory this is the strong bare-coupling regime. The continuum limit needs the coupling to go to zero, where b/a grows without bound. The repository's theorem SC-1 (R3-IR three-priority audit, 28 October) shows that the normalised magnetic strength diverges along its Penrose refinement trajectory. No amount of sharpening the constants here changes that.
- No physical time or kinetic normalisation is selected: a_e and b_f are inputs (PF-I15 records that the source geometry does not select them).
- No infinite-volume dynamics, Osterwalder-Schrader reconstruction, refinement-uniform estimate or statement about gauge groups other than SU(2).
- From the complex it uses only face lengths, how many faces share a link, and orientations; otherwise only the sizes of the couplings. It therefore shows **no advantage of the Penrose-Fibonacci geometry over the cubic lattice**, and does not address PF-G3 or PF-G4.
- P0-P5 and PF-G0 to PF-G5 remain open.

## 7. Reproduce

`python3 research/verification/verify_pf_i16_uniform_vacuum_hessian_2026_11_30.py` (numpy, scipy). It tests facts (b)-(d), the lemma and the Hessian inequality on random Peter-Weyl series on small link sets, and compares the fixed point with a direct diagonalisation for a single plaquette. These are tests, not the proof.
