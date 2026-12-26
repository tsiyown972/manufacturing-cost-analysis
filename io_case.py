import csv,math,json
from pathlib import Path
from itertools import product
from collections import defaultdict,Counter
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
def get(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))
def read(n):return get(DATA/(n+'.csv'))[1:]
def save(n,h,rows,folder=OUT):
    with (folder/(n+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
