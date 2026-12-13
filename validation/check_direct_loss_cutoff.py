"""Selected oscillator-dimension checks for direct propagation recovery."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import numpy as np
from check_direct import load_definitions, ROOT
def main():
    os.chdir(ROOT)
    source=np.load(ROOT/'additional_direct_loss/recovery/checkpoint.npz')
    ns=load_definitions(5,'result, distances = run()')
    ds=np.array([.1,.2])
    xs=np.array([.1])
    ns['fock_size']=lambda d: 1408 if d<.15 else 512
    ns['MS']=(2,)
    with TemporaryDirectory() as tmp:
        ns['OUT']=Path(tmp)
        values=ns['run'](ds,xs)
    base=source['fidelity'][:,0:1,:,2:3]
    for j,delta in enumerate(ds):
        print(f'Delta={delta:.2f}, 100 m, m=2: nominal {base[:,0,j,0]}, enlarged {values[:,0,j,0]}, maximum difference {np.max(abs(base[:,0,j,0]-values[:,0,j,0])):.6g}',flush=True)
    assert np.max(abs(base-values))<1e-5
if __name__=='__main__': main()
