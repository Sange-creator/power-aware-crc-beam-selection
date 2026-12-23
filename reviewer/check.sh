set -eu
python3 reviewer/build.py
dir=$(mktemp -d)
unzip -q BeamReview.zip -d "$dir"
python3 "$dir/BeamReview/replay.py" "$PWD/Week1/data/Gathered_data_DEV"
