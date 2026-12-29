set -e
python3 g55c.py fit V2 all & python3 frozen.py tune; wait
python3 g55c.py settings V2 all
python3 - <<'P'
import hashlib,json
json.dump({f:hashlib.sha256(open(f,'rb').read()).hexdigest() for f in ('g55c.py','m_V3_all.pkl','h_V3_all.json','list_all.json')},open('FROZEN.json','w'),indent=1)
P
git add PROTOCOL.md .gitignore g55.py g55c.py diag.py frozen.py go.sh *.json *.txt v2.log v3.log
git commit -qm "G55: V3 passes on development sites; model, settings and rival frozen before the single run on F, H, C" -- . && git push -q
python3 frozen.py run
