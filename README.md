# Beam search at new mmWave sites

How many beams must a roadside receiver measure before it can stop? This project studies how a search trained in simulation performs on real 60 GHz recordings when the location or driving conditions change.

[Read the paper draft](paper/unseen/ojcoms/main.pdf) · [Supplement](paper/unseen/supplement.pdf) · [Experiment index](Paper2/README.md) · [Data and setup](docs/README.md)

## One result to start with

In a [test on previously unseen recordings](Paper2/G62/REPORT.md), the receiver aimed to miss at most 10% of requests. A miss means choosing a beam more than 1 recorded dB below the strongest available beam.

| Stopping rule | Average beams measured out of 64 | Miss rate |
| --- | ---: | ---: |
| Stricter setting (2%) | 6.8 | 3.9% |
| Automatically selected setting (5%) | 5.0 | 11.8% |

The percentages in the rule names describe how the thresholds were set in simulation. The table shows the original frozen test. The recordings came from a familiar street, and [correcting the antenna direction](Paper2/G62/REPORT.md) changed the result. Performance at a new location remains an open question.

## Explore the research

| I want to… | Start here |
| --- | --- |
| See how the search works | [Neural model](Paper2/G33/net64.py) · [Choosing four beams together](Paper2/G36/REPORT.md) |
| Compare simulation and measurements | [Simulated cities](Paper2/G31/REPORT.md) · [Recorded drives](Paper2/G61/REPORT.md) |
| Check a result | [Reproduction guide](docs/README.md#reproduce-a-result) · [Corrections](docs/ERRATA.md) |
| See earlier studies | [Weekly experiments, audits and beam management](history/README.md) |
| Follow the project history | [Research log](docs/LOG.md) · [Decisions](docs/DECISIONS.md) |

## Quick check

From the repository root, run an integrity and arithmetic check on the archived Week 14 results. It uses only the Python standard library.

```sh
python3 history/review/verify.py
```

Look for `verified` on the first line. This check covers one historical audit. For the paper's data dependencies, see the [research guide](docs/README.md).

## License

The [MIT license](LICENSE) covers the code. [Dataset, map and manuscript terms](docs/README.md#rights-and-attribution) are separate.
