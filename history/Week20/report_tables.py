"""Update only the generated Markdown blocks of REPORT.md after replay."""
import re
from pathlib import Path
import pandas as pd

H=Path(__file__).resolve().parent

def insert(text,key,table):
    begin='<!-- '+key+' -->'
    end='<!-- end '+key+' -->'
    if begin not in text:
        assert key in text
        text=text.replace(key,begin+'\n'+end)
    return re.sub(begin+'.*?'+end,begin+'\n'+table+'\n'+end,text,flags=re.S)

def primary(a,b):
    lines=['| Noise SD | v1 readings | Miss | BeamCount readings | Miss | Neural savings |',
           '|---|---:|---:|---:|---:|---:|']
    for sigma in [0.,.5,1.]:
        v,c=(a.loc[(sigma,'safe',m)] for m in ('net','count'))
        lines.append(f'| {sigma:g} dB | {v.reads:.2f} | {v.miss:.2%} | {c.reads:.2f} | {c.miss:.2%} | {1-v.reads/c.reads:+.2%} |')
    feedback=['| 0.5 dB | Probes per round | Reads | Rounds | Miss | Fallback | Cost at 3 per round incl. setup |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for batch,frame in [(1,a),(4,b)]:
        for name,code in [('v1','net'),('BeamCount','count')]:
            row=frame.loc[(.5,'safe',code)]
            feedback.append(f'| {name} | {batch} | {row.reads:.2f} | {row.rounds:.2f} | {row.miss:.2%} | {row.fallback:.2%} | {row.cost_3:.2f} |')
    return '\n'.join(lines),'\n'.join(feedback)

def coin(a):
    lines=['| Noise | Batch | v1 readings | Miss | BeamCount readings | Miss |',
           '|---|---:|---:|---:|---:|---:|']
    for batch,sigma in [(1,.5),(4,.5),(1,1.)]:
        v,c=(a.loc[(batch,sigma,m)] for m in ('net','count'))
        lines.append(f'| {sigma:g} dB | {batch} | {v.readings:.2f} | {v.miss:.2%} | {c.readings:.2f} | {c.miss:.2%} |')
    return '\n'.join(lines)

if __name__=='__main__':
    p=H/'REPORT.md'
    text=p.read_text()
    a,b=primary(*(pd.read_csv(f/'overall.csv',index_col=[0,1,2]) for f in (H,H/'batch4')))
    c=coin(pd.read_csv(H/'coin_overall.csv',index_col=[0,1,2]))
    for key,t in zip(['SEQUENTIAL_TABLE','BATCH_TABLE','COIN_TABLE'],[a,b,c]):
        text=insert(text,key,t)
    p.write_text(text)
