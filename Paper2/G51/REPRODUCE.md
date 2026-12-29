# Reproducing the draft 5 checks

Run from the repository root. The local machine used Apple M1, Python 3.14.7, NumPy 2.4.4 and PyTorch 2.11.0. The checks also use pandas. Timing varies with processor load.

## Check the saved results without raw data or network weights

    python3 Paper2/G51/uncertainty.py
    python3 Paper2/G51/check.py

The first command uses G51/A.npz, B.npz and E.npz. The second also uses G48/table.npz and the G51 and G52 compressed result files. See the G51 report for array columns. G53 supplies all three repetitions per request with the same schema as G52.

## Recreate the analysis from recordings

Use a separate working copy to preserve the saved runs. Obtain the development recordings and calibrated positions in the layout of [the data register](../../docs/DATA.md). The MPS replay uses the three G33 network weights, the G36 joint rule, G22 alignment and G13 kernel choices. The local G48 play files and G37 traces are outside version control. To regenerate the G48 inputs on these three development sites only, run the following in separate processes.

    python3 -c "import sys; sys.path.insert(0,'Paper2/G48'); import g48; g48.net(4,100,('A','B','E'))"
    python3 -c "import sys; sys.path.insert(0,'Paper2/G48'); import g48; [g48.cpujob(('list',g)) for g in 'ABE']"

G52 and G53 need only the calibration rows of the G37 four-beam traces for the first ten splits. If these traces are absent, generate just these rows with the helper below. It writes a separate cache and never replaces G37 traces.

    python3 Paper2/G52/calibration.py
    python3 Paper2/G51/g51.py
    python3 Paper2/G52/g52.py
    python3 Paper2/G53/g53.py

Run the two checks above afterwards. Calibration on different devices may give numerical differences. The timing programs compare served losses and lengths to the G48 replay and print mismatches. The saved timings used the original G37 traces.
