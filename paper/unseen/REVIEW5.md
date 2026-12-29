# Draft 5 · Fresh review panel, 29 December 2026

Three new AI reviewers scored the draft after G51 and G52, then scored the revision after G53 and the uncertainty checks. These internal scores reflect different criteria and reviewers from draft 4. They do not estimate the probability of journal acceptance.

| Reviewer | First score | Final score | Verdict |
|---|---:|---:|---|
| IEEE TWC editor perspective | 6.5 | 7.0 | Reject and invite resubmission |
| Statistician | 7.6 | 8.6 | Minor revision as an exploratory paper |
| Wireless engineer | 6.9 | 8.1 | Minor revision as an exploratory replay study |

## Rubrics

Each component is out of two. Both passes used the same criteria for each reviewer.

| Reviewer | Criteria in order | First | Final |
|---|---|---|---|
| Editor | Novelty, correctness, validation, practical significance, clarity and reproducibility | 1.3 / 1.7 / 1.1 / 0.9 / 1.5 | 1.3 / 1.8 / 1.2 / 1.0 / 1.7 |
| Statistics | Theory, design, uncertainty, claim calibration, auditability | 1.9 / 1.4 / 1.2 / 1.8 / 1.3 | 1.9 / 1.5 / 1.7 / 1.9 / 1.6 |
| Engineering | Implementation, deployment realism, fairness, evidence, clarity | 1.8 / 0.9 / 1.5 / 1.3 / 1.4 | 1.9 / 1.2 / 1.8 / 1.5 / 1.7 |

## What the new tests changed

The [optimized static list](../../Paper2/G51/REPORT.md) won on average cost at all three development sites when a feedback round costs 14 readings. The network needed 1.39 extra reading equivalents on average. The post hoc paired 95% interval of 0.74 to 2.07 measures split randomness conditional on these recordings and fitted methods. Individual cost gaps at two sites are sensitive to splits. The tuned list also won on modeled rate in every case at this cost at each site. The 12 cases share data.

[Request timing](../../Paper2/G52/REPORT.md) extends the previous per-round benchmark to selection through service. [Caching reusable inputs for both methods](../../Paper2/G53/REPORT.md) preserved the list's advantage. The revision explains variable round sizes, receiver-local assumptions, the uncertain dB scale and correlated timing positions. [Reproduction instructions](../../Paper2/G51/REPRODUCE.md) include the recorded arrays, timing workload and regeneration steps.

## Why the TWC recommendation remains negative

The new evidence weakens the case for deploying the adaptive network. Fewer beam readings did not buy lower latency or higher modeled rate at 14. Adding one sweep per drive still left the network above 10% observed misses at four of six sites. The four-beam comparison followed a failed protocol gate. Fresh chronological validation with frozen competitors, real RF and feedback timing, and a timed fixed search remain open. Only the software portion ran on physical hardware.

The [paper](main.pdf) remains a draft. Both authors must resolve the contact, funding and review marks, check the related manuscript status and verify the release files in the [checklist](submission/CHECKLIST.md).
