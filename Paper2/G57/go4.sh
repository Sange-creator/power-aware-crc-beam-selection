while pgrep -f "g55r.py" >/dev/null; do sleep 2; done
cd ../G55; python3 order.py run
cd ../G57; python3 g57.py ordernet; python3 g57.py ordergp; python3 g57.py score
cd ../G56; for k in aci_net aci_list table; do python3 open.py $k; done
