"""Recheck reported Gaussian quantities and Appendix C internal consistency."""
from pathlib import Path
import sys
from itertools import product
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
import Figure7_Gaussian_loss_and_Table1 as g

def explicit(m,E,S,Nkey):
    N,pull,frame=g.ideal(m)
    J=np.zeros((4,4,4),complex)
    for e in range(4):
        for hs in product(range(4),repeat=m+1):
            f=0
            for j,h in enumerate(hs): f^=frame[j,h]
            for r,(sign,labels) in enumerate(pull):
                os=[g.adj((S if j==0 else Nkey)[h],g.P[k]) for j,(h,k) in enumerate(zip(hs,labels))]
                O=g.adj(E[e],g.adj(N,sign*g.kron_all(os)))
                J[e^f]+=np.kron(O.T,g.P[r])/4
    return J

def main():
    with threadpool_limits(limits=2):
        table=np.genfromtxt(ROOT/'data/Table1_Gaussian_lossless.csv',delimiter=',',names=True)
        expected=np.array([[.9845,1],[.9845,1],[.9845,1],[.9400,.9987],[.9399,.9985],[.9399,.9982],[.8511,.7946],[.8458,.7553],[.8406,.7186]])
        np.testing.assert_allclose(np.c_[table['fidelity'],table['Ic']],expected,atol=5.1e-5,rtol=0)
        for delta in (.1,.2,.3):
            for m in (2,3,4):
                for eta in (1,10**(-.04)):
                    a=g.calculate(delta,m,eta,eta,cutoff=61)
                    b=g.calculate(delta,m,eta,eta,cutoff=81,i=m-1)
                    error=max(abs(np.array(a)-b))
                    print('cutoff/receiver',delta,m,eta,error,flush=True)
                    # At the small-Delta nearly noiseless point, tiny eigenvalues are roundoff sensitive.
                    assert error<1e-9
        q=g.Grid(.3); E=g.instruments(q); S=g.instruments(q,.97); N=g.instruments(q,.91)
        J=g.grouped(2,E,S,N); J2=explicit(2,E,S,N)
        print('256 branches: max abs element error',np.max(abs(J-J2)))
        np.testing.assert_allclose(J,J2,atol=1e-12,rtol=0)
        J=g.grouped(2,E,E,E)
        Jlogical=sum(np.kron(g.I,p)@jj@np.kron(g.I,p).conj().T for p,jj in zip(g.pauli_frame,J))
        print('virtual corrected fidelity at .30, m=2',g.fidelity(Jlogical))
        A=np.trace(E.reshape(4,2,2,2,2),axis1=2,axis2=4)
        B=A-np.trace(A,axis1=1,axis2=2)[:,None,None]*g.I/2
        vals,U=np.linalg.eigh(B)
        absolute=(U*np.abs(vals)[:,None,:])@U.conj().transpose(0,2,1)
        print('encoder flag lower upper',np.sum(abs(vals))/2,np.linalg.eigvalsh(absolute.sum(axis=0))[-1])
        assert abs(g.fidelity(Jlogical)-.9753)<5e-5
if __name__=='__main__': main()
