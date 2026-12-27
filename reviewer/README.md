# Reviewer package | baseline 60b6c2e plus Weeks 15–17
Python 3.14.7 CPU on macOS. Use a fresh environment. From the extracted BeamReview directory run

    python3 -m pip install -r requirements.txt
    python3 replay.py

The runner checks digests then works on temporary copies. It recomputes the G10 primary cost adjustment from simulated arrays, tests a sequential search implementation, retrains six lightweight networks and checks all numeric result rows. It prints the measured summary. For the optional measured refit obtain the data separately and run

    git clone https://github.com/jmoraispk/Position-Beam-Prediction.git /tmp/beam-source
    git -C /tmp/beam-source checkout a95188eb527b94cc93d83e0b56d0f8cc27ae4dbf
    python3 replay.py /tmp/beam-source/Gathered_data_DEV

Use only 1,2,3,4,7. Follow DeepSense and Morais/Alkhateeb terms. No raw measured data included. Simulation derived from OpenStreetMap contributors (https://www.openstreetmap.org/copyright, ODbL). Compressed simulation subsets omit unused arrays, so container hashes differ from original logs. For review only. Verify rights before public release. This package starts at cached features, not raw ray tracing. Historical G8/G9 sensitivity summaries are provided for context only. Do not run legacy experiments in this subset. No original Ray2 training or fresh confirmation is claimed.
