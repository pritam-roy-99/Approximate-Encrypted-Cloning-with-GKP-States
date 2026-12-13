"""Run the notebooks without Jupyter, using the same source cells."""
import argparse
import json
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def execute(path):
    print(f'Running {path.name}',flush=True)
    ns={'__name__':'__main__'}
    for i,cell in enumerate(json.loads(path.read_text())['cells']):
        if cell['cell_type']=='code':
            exec(compile(''.join(cell['source']),f'{path.name}:cell{i}','exec'),ns)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('group',choices=['main','direct-loss','gaussian-and-lossless','plots'])
    args=p.parse_args()
    os.chdir(ROOT)
    os.environ.setdefault('MPLBACKEND','Agg')
    groups={'main':(1,2,3,4,5,6,7,8,9),'direct-loss':(5,6,7,8),'gaussian-and-lossless':(1,2,3,4,9),'plots':(4,8)}
    for k in groups[args.group]:
        execute(next((ROOT/'notebooks').glob(f'{k:02d}_*.ipynb')))
if __name__=='__main__': main()
