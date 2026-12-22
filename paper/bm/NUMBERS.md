# NUMBERS: every number in DRAFT.md and where it comes from

Paths are relative to the project root. "L" = line number in the file as committed at 68c7b2f (2026-12-22). Design parameters (e.g. 64 beams, α) are traced to the protocol that fixed them. Derived values (a range or difference computed from listed values) are marked **derived** with the inputs named. Nothing here comes from G2, PC theory, Week 1–13 or ERRATA, and nothing from College Ave (E4 not run).

## Abstract and Introduction

| Number in draft | Meaning | Source |
|---|---|---|
| 64 beams; 8 read (every 8th); 56 ranked | Codebook size; B8 Set-B; Set-A \ Set-B | `BM/E1/PROTOCOL.md` L17–22 (B8 = 8 readings); 56 = 64 − 8 (derived); `BM/E5/summary.txt` L5 (K_b = 56 = all remaining) |
| 1 dB | Miss tolerance x (primary) | `BM/E1/PROTOCOL.md` L23 |
| 0.137, 0.048 at target 0.10 | E0 lookup borrowed miss, towers B and E | `BM/E0/summary.txt` L19 (`lookup BOR`), L263 (E0-H1) |
| 0.148 and 0.058 | E0 transfer borrowed miss, towers B and A | `BM/E0/summary.txt` L24 (`transfer BOR`), L263 |
| 0.3–1.4% | FIXK-8 1 dB miss, s1–s4: 0.0029, 0.0049, 0.0051, 0.0140 | `BM/E1/summary.txt` L132–135 (E1-H3) |
| 6.1–9.5% | C8 miss, s1–s4: 0.0607, 0.0690, 0.0643, 0.0953 | `BM/E1/summary.txt` L132–135 |
| 16 readings | FIXK-8 / C8 readings | `BM/E1/summary.txt` L22, L68 (`reads 16.00`) |
| four of five scenarios | E1-H3 PASS 4/5 | `BM/E1/summary.txt` L131 |
| 20-reading coarse search; at most 0.3% | C4 readings 20; C4 miss max 0.0033 (s3) | `BM/E1/summary.txt` L21, L69/80/91/102 |
| about 15 readings | Primary reads s1–s4: 15.64, 15.66, 14.71, 14.71 | `BM/E1/summary.txt` L62, L73, L84, L95 |
| 0.9–2.2% | Primary miss s1–s4: 0.0220, 0.0088, 0.0144, 0.0130 | `BM/E1/summary.txt` L62, L73, L84, L95 |
| 0 violations in 7.9 million (7,938,000) | Lemma check | `BM/E2/summary.txt` L40, L352 |
| 5.3% vs 2.0% (s7 fixed top-8 vs conformal) | 0.0533 vs 0.0196 | `BM/E1/summary.txt` L112, L106 |
| α + 0.03 with 19 sweeps | E5-H1 rule and n | `BM/E5/summary.txt` L411; `BM/E5/PROTOCOL.md` L51 |
| 60 GHz | DeepSense carrier | `docs/DATA.md` L13 |
| 51 simulated towers | 17 cities × 3 | `BM/E3/summary.txt` L1, L4 |

## III. System model

| Number | Meaning | Source |
|---|---|---|
| M = 64 | Codebook size | `BM/E1/PROTOCOL.md` L23 ("best of all 64") |
| {1, 9, …, 57} | B8 indices | `BM/E4/PROTOCOL_DRAFT.md` L38 (pre-check) |
| R = 8 + K | Readings | `BM/E1/summary.txt` L5; `BM/E2/summary.txt` L6 |
| x = 2, 3 dB secondary | KPIs | `BM/E1/PROTOCOL.md` L23 |
| α = 0.02 primary; 0.10 in E0/E5 | Targets | `BM/E1/PROTOCOL.md` L79; `BM/E0/summary.txt` L3; `BM/E5/summary.txt` L5 |
| 6 fit; n ∈ {19, 49} | Budget | `BM/E1/PROTOCOL.md` L51–52 |
| N ∈ {1, 2, 4}, q ∈ {0, 1, 2} | Report model | `BM/E2/PROTOCOL.md` L19–24 |
| (1 − p)R + 64p, p = n/H; C4 20, C8 16 | Amortised cost | `BM/E2/summary.txt` L7 |
| < 3, 3–6, ≥ 6 dB | Peak-over-floor bins | `BM/E0/PROTOCOL.md` §4 ("SNR strata") |

## IV. Method

| Number | Meaning | Source |
|---|---|---|
| 2 × 128 ReLU; 64 logits | MLP-B architecture | `BM/E1/PROTOCOL.md` L35 |
| 4000 steps | Pretraining steps | `BM/E2/summary.txt` L13 |
| 6 fit sweeps; seeds 0, 1, 2 | Fine-tune / seeds | `BM/E1/PROTOCOL.md` L35 |
| 0.542–0.560 (A), 0.463–0.484 (B), 0.139–0.144 (E) | Target top-1 before fine-tune, B8 MLP-B, seeds 0–2 | `BM/E1/summary.txt` L9–11, L26–28, L43–45 |
| ⌈(1 − α)(n + 1)⌉; K = 56 if index > n | Conformal rule | `BM/E1/PROTOCOL.md` L27 |
| α = 0.02 needs n = 49 | | `BM/E1/PROTOCOL.md` L62 |
| n = 19 → 64 readings | α = 0.02 at n = 19 returns all | `BM/E1/summary.txt` L169 (`R n19 B8 MLP-B a0.02 x1 … 64.0`) |
| 0 mismatches | miss ⇔ S > K check | `BM/E5/summary.txt` L10, L15, L20 (`S_gt_K_eq_served_below_thr_mismatch: 0`) |
| ≤ 3 per drive, ⌈n/3⌉ drives | Calibration sampling | `BM/E1/PROTOCOL.md` L53 |
| 7,938,000; 0; 0 | Lemma checks, violations, certified-not-good | `BM/E2/summary.txt` L40 |
| q = 2, x = 1 degenerate | Protocol design error | `BM/E2/REPORT.md` L22 |
| O1 < 6, O2 6–12, O3 ≥ 12 dB | Observable bins | `BM/E5/PROTOCOL.md` L21–24; `BM/E5/summary.txt` L5 |
| ⌈1/α⌉ − 1; K_b = 56 | Mondrian fallback | `BM/E5/summary.txt` L5 |
| 9–18 sweeps → largest score | | `BM/E5/REPORT.md` L39 |

## V. Setup

| Number | Meaning | Source |
|---|---|---|
| Scenarios 1, 2, 3, 4, 7; towers A = {1,2}, B = {3,4}, E = {7} | Dev data | `BM/E1/summary.txt` L1–2 |
| 5396 / 62; 3354 / 124; 856 / 62 | Samples / sequences per tower | `BM/E1/summary.txt` L8, L25, L42 |
| 29, 33, 52, 72, 62 sequences | Per scenario | `BM/E0/summary.txt` L7–11 |
| Locked 5, 6, 8, 9, College Ave | Guarded | `BM/E1/summary.txt` L2; `CLAUDE.md` rule 1 |
| 3.7%, 4.1%, 9.8%, 21.9%, 53.4% | Share < 3 dB, s1/s2/s3/s4/s7 | `BM/E0/summary.txt` L114–118 (shares 0.037/0.041/0.098/0.219/0.534) |
| 2.8 dB vs 8.5 dB | Median peak-over-floor, s7 vs s1 | `BM/E0/summary.txt` L118, L114 |
| E0: α 0.10, n ∈ {9, 19}, 6 fit, 2000 splits | | `BM/E0/summary.txt` L3 |
| E1: α ∈ {0.10, 0.05, 0.02}, x ∈ {1,2,3}, n ∈ {19, 49}, 1000 splits | | `BM/E1/summary.txt` L3–4 |
| E2: N, q, H ∈ {500, 1000, 2000, 5000}, 1000 splits | | `BM/E2/summary.txt` L4; L273–330 (H columns) |
| E3: 17 × 3, α 0.02, n 49, 200 splits | | `BM/E3/summary.txt` L1–2 |
| E5: α 0.10, n 19 primary; 0.10/0.05 at n 49; 1000 splits | | `BM/E5/summary.txt` L4–5 |
| 30,000 values | E0 independent check | `BM/E0/REPORT.md` L10 |
| 600 of 600 | E1 independent check | `BM/E1/REPORT.md` L10 |
| 8,400 of 8,400 | E2 independent check | `BM/E2/REPORT.md` L10 |
| 108 split-settings | E5 independent check | `BM/E5/REPORT.md` L10 |
| earliest 50% / latest 50% | Arm T | `BM/E1/PROTOCOL.md` L59 |
| 1000 bootstrap draws | Two-level CI | `BM/E1/summary.txt` L3 |
| C4 20, C8 16 readings | Baselines | `BM/E1/summary.txt` L21–22 |
| K ∈ {1, 2, 4, 8, 12} | FIXK | `BM/E1/summary.txt` L3 |
| Seed bases 77,000 / 88,000 / 99,000 / 111,000 / 122,000 | E0/E1/E2/E3/E5 | `BM/E0/e0.py` L63; `BM/E1/PROTOCOL.md` L66; `BM/E2/summary.txt` L4; `BM/E3/summary.txt` L2; `BM/E5/summary.txt` L4 |
| 13.4 min; 7.3 min; 1.8 min; 15.7 min + 46 s; 83 s | Runtimes | `BM/E0/REPORT.md` L12; `BM/E1/REPORT.md` L12; `BM/E2/REPORT.md` L12; `BM/E3/REPORT.md` L16; `BM/E5/REPORT.md` L12 |
| M1, 8 GB | Machine | `CLAUDE.md` ("Environments") |

## VI-A (Claim 1), Table I

| Number | Meaning | Source |
|---|---|---|
| All cells of Table I | E0 arm R, n = 9, LOC/BOR/RW, lookup and transfer | `BM/E0/summary.txt` L16, L19, L20, L21, L24, L25 |
| [0.129, 0.145], [0.042, 0.053], [0.054, 0.063], [0.138, 0.159] | Two-level CIs for BOR | `BM/E0/summary.txt` L19, L24, L263 |
| K2 not triggered | E0-H1 | `BM/E0/summary.txt` L263 |
| 0.112, 0.110, 0.061 | Lookup RW | `BM/E0/summary.txt` L20 |
| 0.090–0.095 | LOC range over towers and rankers | `BM/E0/summary.txt` L16, L21 (derived range) |
| 0.239 → 0.148 | In-sample vs cross-fitted transfer B | `BM/E0/REPORT.md` L49 |
| 3 towers | | `BM/CLAIMS.md` L16 |

## VI-B (Claim 2)

| Number | Meaning | Source |
|---|---|---|
| E0-H2 PASS | LOC valid | `BM/E0/summary.txt` L264 |
| 0.0147, 0.0137, 0.0196 | Tower-level primary miss, arm R | `BM/E1/summary.txt` L149 |
| 0.0220 vs 0.0214; 0.0088, 0.0144, 0.0130, 0.0196 | E1-H5 per scenario | `BM/E1/summary.txt` L143–148 |
| α + 3·SE + 0.005: 0 cells | Self-check | `BM/E1/summary.txt` L151 |
| 7%, 4%, 14% | P(miss > 2α), single draw | `BM/E1/REPORT.md` L62 |

## VI-C (Claim 3), Table II

| Number | Meaning | Source |
|---|---|---|
| All cells of Table II with CIs | FIXK-8 vs C8 | `BM/E1/summary.txt` L132–136 |
| 98–99% vs 90–94% | Hit rate at 16 readings | `BM/E1/REPORT.md` L51 |
| 4 of 5 | E1-H3 | `BM/E1/summary.txt` L131 |
| 50 of 51 | Simulated E3-H5 | `BM/E3/REPORT.md` L51; `BM/E3/summary.txt` L9 (0.980) |

## VI-D (Claim 4), Table III

| Number | Meaning | Source |
|---|---|---|
| Primary arm R row | | `BM/E1/summary.txt` L62, L73, L84, L95, L106 |
| Primary arm T row | | `BM/E1/summary.txt` L63, L74, L85, L96, L107 |
| FIXK-8 row | | `BM/E1/summary.txt` L68, L79, L90, L101, L112 |
| C4 row | | `BM/E1/summary.txt` L69, L80, L91, L102, L113 |
| C8 row | | `BM/E1/summary.txt` L70, L81, L92, L103, L114 |
| 14.71–15.66; 0.88–2.20% | Primary s1–s4 ranges | derived from L62, L73, L84, L95 |
| 0–0.33% | C4 s1–s4 range | derived from L69, L80, L91, L102 |
| K1 PASS 4/5 | E1-H1 | `BM/E1/summary.txt` L119–124 |
| 0.02 margin | K1 rule | `BM/E1/PROTOCOL.md` L83 |
| 20–25% fewer; 1–2% miss | Honest form | `BM/E1/REPORT.md` L41 |
| 4–5 fewer readings | | `BM/E1/REPORT.md` L52 |
| 20.99 (s7) | | `BM/E1/summary.txt` L106 |
| 33–38 beams at ~9% | E0 GPS lists | `BM/E1/REPORT.md` L35, L50 |
| 4× oversampled | Codebook | `BM/E1/REPORT.md` L52, L65 |
| 26.86–34.52 | GEO readings (outside ledger) | `BM/E1/summary.txt` L126–130 (range of 32.21, 32.25, 34.52, 34.46, 26.86) |

## VI-E (Claim 5)

| Number | Meaning | Source |
|---|---|---|
| 0.139–0.144 | s7 target top-1 before fine-tune | `BM/E1/summary.txt` L43–45 |
| 0.0533 | Fixed top-8 at s7 | `BM/E1/summary.txt` L112 |
| 0.0196 / 20.99 | Conformal at s7 | `BM/E1/summary.txt` L106 |
| 0.0029–0.0140 at 16 | Fixed top-8 s1–s4 | `BM/E1/summary.txt` L68, L79, L90, L101 |

## VI-F (Claim 6)

| Number | Meaning | Source |
|---|---|---|
| 0.0253, 0.0088, 0.0110, 0.0111, 0.0158; limit 0.04 | E1-H4 | `BM/E1/summary.txt` L137–142; `BM/E1/PROTOCOL.md` L86 |
| 0.0163, 0.0111, 0.0158 | Tower-level arm T | `BM/E1/summary.txt` L149 |
| 0.0014, 0.0005, 0.0004 | E2-H4 arm T, N4q2 | `BM/E2/summary.txt` L348–351 |
| ≤ 0.0903 vs 0.15 | E5-H4 max bin miss (E O1) | `BM/E5/summary.txt` L431–440 |
| 0.145 [0.125, 0.168]; one of six cells | E0-H3 FAIL | `BM/E0/summary.txt` L49, L265; `BM/E0/REPORT.md` L42 |

## VI-G (Claim 7), Table IV

| Number | Meaning | Source |
|---|---|---|
| All cells of Table IV | FULL, N4q2, N2q1 (= N2q0), N4q1 (= N4q0), C4 | `BM/E2/summary.txt` L258–271 |
| 0.0009, 0.0005, 0.0015 | E2-H1 tower-level | `BM/E2/summary.txt` L332–335 |
| +10.55 to +13.75 | E2-H2 | `BM/E2/summary.txt` L336–341 |
| 49 probes; H = 2000 | | `BM/E2/summary.txt` L7; `BM/E2/PROTOCOL.md` L47 |
| 27.09–35.44 | E2-H3 amortised | `BM/E2/summary.txt` L342–347 |
| 1–2 readings | Fine-report extra cost | `BM/E2/REPORT.md` L63 |
| 17.90, 17.93, 17.47, 17.47; 23.51 | N4q1 amortised at H = 2000 | `BM/E2/summary.txt` L284, L295, L306, L317, L328 (N4q1 rows, H2000 column) |
| "given a calibrated cell" | Pre-registered decision | `BM/E2/REPORT.md` L57; `BM/E2/PROTOCOL.md` L79 |

## VI-H (Claim 8)

| Number | Meaning | Source |
|---|---|---|
| 0.034; 0.152 [0.142, 0.162]; 0.179 [0.146, 0.207] | Tower E bins, lookup LOC, R, n = 9 | `BM/E0/summary.txt` L123 |
| 0.090 | Tower E marginal | `BM/E0/summary.txt` L16 |
| 0.123 [0.114, 0.132] | Tower B ≥ 6 dB | `BM/E0/summary.txt` L122 |
| 17.8 raw, 4.8 floor-subtracted | Beams within 1 dB, s7 | `BM/E0/summary.txt` L118 |
| 0.1575; 0.0907 | E5 marginal 3–6 dB, towers E, B | `BM/E5/summary.txt` L53, L44 |
| 3.1% | Tower E ≥ 6 dB test share | `BM/E0/summary.txt` L260 |
| 9 sequences | | `BM/E0/REPORT.md` L67 |

## VI-I (Claim 9), Table V

| Number | Meaning | Source |
|---|---|---|
| 0.0407/29.69; 0.0707/11.97 | Tower A MOND / MARG | `BM/E5/summary.txt` L28, L32 |
| 0.0381/21.90; 0.0742/11.80 | Tower B | `BM/E5/summary.txt` L37, L41 |
| 0.0819/15.10; 0.0885/14.45 | Tower E | `BM/E5/summary.txt` L46, L50 |
| 0.0453 vs 0.0730; 0.0491 vs 0.0907; 0.1454 vs 0.1575 | Worst true bin | `BM/E5/summary.txt` L421–424 |
| 60.2%; 95.7%; none | Fallback frequency | `BM/E5/summary.txt` L443–445 (fallback 0.602; 0.957; 0.000 for O1 at E) |
| 0.13; 0.0822 | α + 0.03; max judged bin | `BM/E5/summary.txt` L411–420 |
| +9.09 to +18.64; s7 +0.65; 1/5 | E5-H3 | `BM/E5/summary.txt` L425–430 |
| 12.40 vs 11.64 (+0.76); 26.2% | n = 49 descriptive, towers A, B | `BM/E5/summary.txt` L449–450 |
| 2–2.5× | Extra reads at A, B | `BM/E5/REPORT.md` L40 |
| 99.6% | Tower E one observable bin | `BM/E5/summary.txt` L21 (0.99649533) |

## VI-J (E4)

No numbers. All results **[E4 pending owner approval]**. Design facts (CA1, CA2, hypotheses C-H1..C-H6) from `BM/E4/PROTOCOL_DRAFT.md` L18–21, L58–63.

## VII. Simulation (SIMULATED), Table VII

| Number | Meaning | Source |
|---|---|---|
| DeepMIMO v4, 28 GHz, 17 × 3 | | `BM/E3/summary.txt` L1; `BM/E3/REPORT.md` L5 |
| 16-element array, 64 beams | Codebook | `BM/E3/REPORT.md` L21 |
| other 16 cities | Pretrain | `BM/E3/REPORT.md` L26 |
| 200 splits per tower | | `BM/E3/summary.txt` L2 |
| 0.0148 / 18.0; 0.0175 / 17.3; 0.025; 0.008 / 20.0; 0.077 / 15.8 | Overview, primary | `BM/E3/summary.txt` L55 |
| fixed top-8 16 readings | | `BM/E3/REPORT.md` L39 |
| 0.0099–0.0198; 0.0003–0.0945 | Tower min–max, CONF and BORROW | `BM/E3/summary.txt` L65–66 |
| no tower > 0.03 | E3-H3 | `BM/E3/summary.txt` L7 |
| 0.980 (50 of 51) | E3-H5 | `BM/E3/summary.txt` L9; `BM/E3/REPORT.md` L51 |
| 78.4% | E3-H4 | `BM/E3/summary.txt` L8 (0.784) |
| 51.0% at −25 dB | Floor sweep, descriptive | `BM/E3/summary.txt` L36 (0.510) |
| 5.9% vs 10% required | E3-H2 / K5 | `BM/E3/summary.txt` L6; `BM/E3/PROTOCOL.md` H2 row |
| 2.0 vs 4–6; 20.7 dB vs 2.1–7.1 dB | Fidelity | `BM/E3/summary.txt` L55, L62 |
| ~35 dB too low | Floor reference | `BM/E3/REPORT.md` L47 |
| 0.59 → 0.22 | Top-1 before/after fine-tune | `BM/E3/REPORT.md` L61 |

## VIII–IX

| Number | Meaning | Source |
|---|---|---|
| 14% | P(miss > 2α) at tower E | `BM/E1/REPORT.md` L62 |
| ≤ 3 per drive | | `BM/E1/PROTOCOL.md` L53 |
| 4× oversampled | | `BM/E1/REPORT.md` L65 |
| 0.1454 | Tower E 3–6 dB under Mondrian | `BM/E5/summary.txt` L49 |
| q = 2 > x = 1 | E2 design error | `BM/E2/REPORT.md` L22 |
| ≤ 2.5% | Effective-rate difference | `BM/E1/REPORT.md` L57 |
| 4–5 readings; 1–2% | Conclusion | `BM/E1/REPORT.md` L52 |
