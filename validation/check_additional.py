"""Cross-check all additional direct-loss results and witness intervals."""
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]/'additional_direct_loss'
f=np.load(ROOT/'recovery/checkpoint.npz')
b=np.load(ROOT/'concealment/checkpoint.npz')
c=np.load(ROOT/'coherent_information/checkpoint.npz')
for a in (b,c):
    np.testing.assert_allclose(f['distances'],a['distances'])
    np.testing.assert_allclose(f['deltas'],a['deltas'])
    np.testing.assert_array_equal(f['ms'],a['ms'])
F=f['fidelity']; B=b['bounds']; C=c['values']
assert F.shape==(3,3,2,11)
assert B.shape==(3,11,2,2)
assert C.shape==(3,3,2,11,3)
assert np.isfinite(F).all() and np.isfinite(B).all() and np.isfinite(C).all()
np.testing.assert_allclose(F,C[...,2],atol=2e-7,rtol=0)
assert np.all(B[...,0]<=B[...,1]+1e-12)
assert np.all(np.diff(B.mean(axis=-1),axis=1)<=2e-7)
assert np.all(C[...,0]>=C[...,1]-2e-6)
print('All 198 fidelities match full-channel code, max error:',np.max(abs(F-C[...,2])))
print('Minimum Ic-Lc:',np.min(C[...,0]-C[...,1]))
print('All 66 concealment witness intervals valid in the finite model, max width:',np.max(B[...,1]-B[...,0]))
