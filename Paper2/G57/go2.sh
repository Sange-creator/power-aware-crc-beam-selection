set -e
cd ../G57; for k in net ordernet gp ordergp score; do python3 g57.py $k; done
cd ../G56; for k in aci_net aci_list table round; do python3 open.py $k; done
(python3 g55r.py fit V2 A & python3 g55r.py fit V2 B & wait); python3 g55r.py fit V2 E
for f in A B E; do python3 g55r.py settings V2 $f; done; python3 g55r.py dev V2
