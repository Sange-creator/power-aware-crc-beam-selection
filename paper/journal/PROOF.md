# Guarantee, with proof (2026-12-24)

## Set-up
D = everything used to order the beams (map sweeps, other sites). A request gives a power vector Z of B beams. For k = 1..B, the search of length k reads a set of beams that depends on D, the position and the powers read so far, and serves beam b_k(Z). It misses if its power is below eta times the largest: L_k(Z) = 1. **Length B reads every beam and serves the strongest, so L_B = 0.** L_k need not fall as k grows.

Safe length of a request: S(Z) = 1 + max{k : L_k(Z) = 1}, and 1 if there is no miss. So S(Z) <= B.

Calibration: sweeps Z_1..Z_n, r = ceil((1 - a)(n + 1)). Use k* = the r-th smallest S(Z_i), or k* = B if r > n.

## Theorem 1
If, given D, the sweeps Z_1..Z_n and the new request Z_{n+1} are exchangeable, then P(L_{k*}(Z_{n+1}) = 1) <= a.

**Proof.** If r > n the length is B and there is no miss. Otherwise a miss at length k* means that k* is in {k : L_k(Z_{n+1}) = 1}, so S(Z_{n+1}) >= k* + 1 > k*. By exchangeability the chance that S_{n+1} is larger than the r-th smallest of S_1..S_n is at most 1 - r/(n + 1) <= a (ties only lower it). This holds for every D, so also on average over D. QED

**Notes.** (1) No monotone loss is needed, because S looks at the *last* miss. This is Corollary 1 of Angelopoulos et al., "Conformal Risk Control" (arXiv 2208.02814), for a 0-1 loss: each loss is replaced by its supremum over longer lengths. We claim no new theory. (2) r <= n needs n >= 9 for a = 0.1. (3) The full scan at length B is essential: cutting the list short instead breaks the bound (our own error E28). (4) Climbing after the list is part of the search, so it is covered.

## Proposition 2: one given calibration set
With independent identically distributed requests, the miss rate given the calibration set is at most a variable with distribution Beta(n + 1 - r, r). For n = 19, r = 18: Beta(2, 18), mean 0.10, above 0.10 with probability at most 0.42, above 0.20 at most 0.083.

**Proof.** Let F be the distribution of S. The miss rate is at most 1 - F(k*). With U_i uniform and S_i = F^{-1}(U_i), F(k*) >= U_(r), which is Beta(r, n + 1 - r). QED

## Remark 3: drift
If the requests are independent but not identically distributed, the bound becomes a + (2/(n + 1)) x sum over i of d_TV(Z_i, Z_{n+1}), given D fixed before the calibration sweeps (from Barber et al., arXiv 2202.13415, eq. (3) with equal weights and Lemma 1; Theorem 2 and Lemma 1 were read on 2026-12-24; the authors state the same chain with weights and say that it also holds for split conformal; inserting equal weights and our loss is ours). Sweeps close in time have smaller distances if the drift is slow. This motivates the rolling window of G17 and **is not a guarantee we can evaluate**: the distances are unknown.

## What the experiments match
A calibration sweep is one random sample of one drive; the test weighs drives equally. So the exchangeable unit is a random sample of a random drive. Requests within one drive are not independent, which the theorem does not need for one request, but which makes misses come in groups.
