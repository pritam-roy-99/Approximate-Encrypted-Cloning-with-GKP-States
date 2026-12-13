"""Cross-check the lossless notebooks against the combined figures and cutoff variations."""
import json
import os
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[1]
def load_definitions(number,stop,replacements=()):
    p=next((ROOT/'notebooks').glob(f'{number:02d}_*.ipynb'))
    namespace={'__name__':'__main__'}
    for cell in json.loads(p.read_text())['cells']:
        if cell['cell_type']!='code': continue
        text=''.join(cell['source'])
        if stop in text: break
        for a,b in replacements: text=text.replace(a,b)
        exec(compile(text,p.name,'exec'),namespace)
    return namespace

def main():
    os.chdir(ROOT)
    f=np.load(ROOT/'data/Figure2a_recovery_data.npz')
    b=np.load(ROOT/'data/Figure2b_concealment_data.npz')
    c=np.load(ROOT/'data/Figure2c_coherent_information_data.npz')
    print('Maximum fidelity discrepancy (independent routines):',np.max(abs(f['fidelity']-c['coherent'][:,:,1])))
    np.testing.assert_allclose(f['fidelity'],c['coherent'][:,:,1],atol=2e-8,rtol=0)
    assert np.all(c['coherent'][:,:,0]>=c['coherent'][:,:,2]-1e-7)
    assert np.all(b['upper']>=b['concealment']-1e-12)
    print('All 63 lossless coherent-information bounds satisfied.')
    with threadpool_limits(limits=2):
        coarse=load_definitions(1,'fidelity = {m:', [('L = 40','L = 32'),('K = 10','K = 8'),('N = 18','N = 14')])
        fine=load_definitions(2,'errors = {m:', [('TOL = 1e-12','TOL = 1e-14')])
        for delta in (.1,.2,.3):
            idx=np.argmin(abs(f['delta']-delta))
            H,h,T=coarse['prepare_contractions'](delta)
            H2,Vd,sigma,P,t_ed,dim=fine['prepare_signal_space'](delta)
            for zi,m in enumerate((2,3,4)):
                rec=coarse['worst_case_fidelity'](coarse['recovery_choi'](m,H,h,T))
                j=fine['signal_choi'](m,H2,Vd,sigma,t_ed,dim)
                lo,hi=fine['concealment_error'](fine['choi_difference'](j,P),dim)
                print(delta,m,'recovery coarse minus nominal',rec-f['fidelity'][zi,idx],
                       'Gram tolerance 1e-14 minus nominal witness midpoint',(lo+hi)/2-b['concealment'][zi,idx],flush=True)
                assert abs(rec-f['fidelity'][zi,idx])<1e-7
                assert abs((lo+hi)/2-b['concealment'][zi,idx])<1e-8
if __name__=='__main__':main()
