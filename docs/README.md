# Research guide

[Home](../README.md) · [Experiment index](../Paper2/README.md) · [Dataset register](DATA.md) · [Known corrections](ERRATA.md)

## Reproduce a result

Choose the result first. Each row has different inputs and checks.

| Result | Instructions | What you need |
| --- | --- | --- |
| Week 14 arithmetic and file integrity | [Audit instructions](../history/review/README.md) | Python 3 and this checkout |
| Earlier beam-search comparisons | [Reviewer package](../history/reviewer/README.md) | Extract [BeamReview.zip](../history/BeamReview.zip) into an empty folder and follow its README |
| Simulated search in four cities | [G31 replay](../history/reviewer/unseen/README.md) | A separate 433 MB artifact archive, excluded from Git |
| Frozen recording test | [Protocol](../Paper2/G62/PROTOCOL.md) · [Stored output](../Paper2/G62/main.txt) · [Interpretation](../Paper2/G62/REPORT.md) | Read the stored results directly. A full replay needs the original recordings and model inputs |
| Paper tables and figures | [Draft build notes](../paper/unseen/README.md) | Check the required local inputs before rebuilding |

### Python environment

For measured-data work, create a virtual environment from the repository root. The pinned dependencies are in [requirements.txt](../requirements.txt).

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

For ray tracing, see the [simulation guide](../Sim/README.md). The original setup used a separate Python 3.12 environment with Sionna RT and Mitsuba. Check the [data register](DATA.md) before downloading anything.

## Find your way around

| Area | Contents |
| --- | --- |
| [Paper draft](../paper/unseen/) | Manuscript, supplement, tables and figures |
| [Related position-aided study](../paper/journal/) | Earlier study of calibrated search lengths |
| [Paper2](../Paper2/README.md) | Numbered experiments on transfer, calibration, beam search and feedback |
| [Earlier studies](#earlier-studies) | Weekly experiments, initial audits and beam management |
| [Project notes](../PROJECT.md) | Working questions, methods and decisions |
| [Literature](LITERATURE.md) | Related research and comparison methods |
| [Research log](LOG.md) · [Decision record](DECISIONS.md) | Chronology, including failed tests and superseded results |

## Earlier studies

Earlier studies are in [history](../history/README.md). Read them in numerical order.

- **Pilots and calibration** · [1](../history/Week1/) · [2](../history/Week2/) · [3](../history/Week3/) · [4](../history/Week4/) · [5](../history/Week5/) · [6](../history/Week6/) · [7](../history/Week7/) · [8](../history/Week8/)
- **Site screening and baselines** · [9](../history/Week9/) · [10](../history/Week10/) · [11](../history/Week11/) · [12](../history/Week12/) · [13](../history/Week13/)
- **Audits and follow-ups** · [14](../history/Week14/) · [15](../history/Week15/) · [16](../history/Week16/) · [17](../history/Week17/) · [18](../history/Week18/) · [19](../history/Week19/) · [20](../history/Week20/)
- [Initial audit](../history/P0/) · [Letter experiments](../history/Letter/) · [Beam management](../history/BM/) · [Early prototypes](../history/archive/)

The [original project overview](https://github.com/Sange-creator/power-aware-crc-beam-selection/blob/523aa31235be061c730bdc6884d0c70c3d122ece/README.md) preserves the detailed historical notes.

## Rights and attribution

- Code is available under the [MIT license](../LICENSE).
- DeepSense 6G and DeepMIMO retain their own terms. See [data sources and licenses](DATA.md).
- Map data and derived map artifacts are © OpenStreetMap contributors, ODbL.
- Papers and reports are © their authors. The IEEE journal class belongs to IEEE.
