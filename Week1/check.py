import pandas as pd
d=pd.read_csv('rescue.csv.gz')
p=d[d.model=='weighted'].pivot_table(index=['site','fold'],columns='policy',values='db')
print(p.round(3))
print('total',pd.read_csv('audit.csv')['samples'].sum())
