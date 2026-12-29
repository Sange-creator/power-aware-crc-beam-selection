cd ../G56; for k in aci_net aci_list table; do python3 open.py $k; done
cd ../G58; python3 g58.py train 0 6000 && python3 g58.py sim 0
cd ../G56; python3 open.py round
(python3 g55r.py fit V2 A & python3 g55r.py fit V2 B & wait); python3 g55r.py fit V2 E
for f in A B E; do python3 g55r.py settings V2 $f; done; python3 g55r.py dev V2
