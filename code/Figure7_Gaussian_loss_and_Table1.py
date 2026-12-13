"""Independent evaluation of Appendix C: embedded logical resources and parity-resolved teleportation."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import csv
import numpy as np
from scipy.special import xlogy
from scipy.optimize import brentq
from threadpoolctl import threadpool_limits

I = np.eye(2, dtype=complex)
P = np.array([I, [[0,1],[1,0]], [[0,-1j],[1j,0]], [[1,0],[0,-1]]], complex)
phi = np.array([1,0,0,1], complex)/np.sqrt(2)
frames = list(product(range(2),repeat=2))
pauli_frame = [np.linalg.matrix_power(P[1],a)@np.linalg.matrix_power(P[3],b) for a,b in frames]
herm = lambda A: (A+A.conj().T)/2
def kron_all(items):
    out=np.ones((1,1),complex)
    for x in items: out=np.kron(out,x)
    return out
def sqrt_psd(a):
    e,U=np.linalg.eigh(herm(a))
    assert e.min()>-1e-9, e.min()
    return (U*np.sqrt(np.maximum(e,0)))@U.conj().T

class Grid:
    def __init__(self,delta,L=40):
        self.w=np.tanh(delta**2); self.h=np.sqrt(np.pi)/np.cosh(delta**2)
        self.L=L; self.j=np.arange(-4*L,4*L+3)
        self.d=np.arange(-4*L-1,4*L+2)
        self.weights=np.zeros((2,2,len(self.j),len(self.d)))
        for mu,nu in frames:
            l,k=np.meshgrid(2*np.arange(-L,L+1)+mu,2*np.arange(-L,L+1)+nu,indexing='ij')
            weights=np.exp(-np.pi*self.w*(l*l+k*k)/2)
            np.add.at(self.weights[mu,nu],(l+k-self.j[0],k-l-self.d[0]),weights)
        G=self.raw([0.],[0.])[0,0]
        self.norm=np.sqrt(G.diagonal().real)
        G=herm(G/(self.norm[:,None]*self.norm[None,:]))
        e,U=np.linalg.eigh(G)
        self.inv=(U/np.sqrt(e))@U.conj().T
        assert np.max(np.abs(self.weyl([0.],[0.])[0,0]-I))<1e-12
    def raw(self,u,v):
        u,v=np.asarray(u),np.asarray(v)
        A=np.exp(-self.w*u[:,None]**2/4+1j*u[:,None]*self.h*self.j/2)
        B=np.exp(-(v[:,None]-self.h*self.d)**2/(4*self.w))
        return np.einsum('uj,abjd,vd->uvab',A,self.weights,B,optimize=True)
    def weyl(self,u,v):
        R=self.raw(u,v)/(self.norm[:,None]*self.norm[None,:])
        return self.inv@R@self.inv
    def displacement(self,a,b):
        x,z=np.sqrt(np.pi)*np.array([a,b])
        return self.weyl([z],[-x])[0,0]*np.exp(-1j*x*z/2)
    def physical_gram(self):
        return herm(np.block([[(-1.)**(b*(c-a))*self.displacement(c-a,d-b) for c,d in frames] for a,b in frames]))

def instruments(grid,eta=1,amplified=False,cutoff=61):
    r=np.arange(-cutoff,cutoff+1)
    r=r[(r%2!=0)|(r==0)]
    u=np.sqrt(np.pi)*r
    w=np.empty((2,len(r)))
    w[:,r==0]=1
    w[0,r!=0]=2*np.sin(np.pi*r[r!=0]/2)/(np.pi*r[r!=0])
    w[1,r!=0]=-w[0,r!=0]
    A=grid.weyl(u if amplified else np.sqrt(eta)*u,u if amplified else np.sqrt(eta)*u)
    coeff=(1-eta)/(2*eta) if amplified else (1-eta)/4
    A*=np.exp(-coeff*(u[:,None]**2+u[None,:]**2))[:,:,None,None]
    B=grid.weyl(-u,u)
    J=[]
    for a,b in frames:
        X=np.einsum('r,s,rsij,rskl->jlik',w[a],w[b],A,B,optimize=True).reshape(4,4)/16
        J.append(herm(X))
    J=np.array(J)
    assert np.linalg.norm(J.sum(axis=0)-np.eye(4)/4)<1e-11
    assert np.linalg.eigvalsh(J).min()>-1e-8, np.linalg.eigvalsh(J).min()
    return J

def adj(J,O):
    d=O.shape[0]
    return 2*np.einsum('iajb,ba->ij', J.reshape(2,d,2,d), O, optimize=True).T

@lru_cache(None)
def ideal(m,i=0):
    # |Gamma_0> in order R,A,S_1,N_1,...,S_m,N_m
    chi=np.array([1,-1j,-(-1j)**(m+1),-1j])
    gamma=sum(chi[k]*np.kron(np.kron(I,P[k])@phi,kron_all([np.kron(P[k],I)@phi]*(m)).ravel())/2 for k in range(4))
    keep=[0,2+2*i]+[3+2*j for j in range(m)]
    rest=[j for j in range(2*m+2) if j not in keep]
    B=gamma.reshape([2]*(2*m+2)).transpose(keep+rest).reshape(2**(m+2),-1)
    N=B@B.conj().T
    # Decoder in order S_i,N_i,other N, then permute back into S_i,N_1,...,N_m.
    V=np.zeros((2**(m+1),)*2,complex)
    for k in range(4):
        bell=np.kron(P[k],I)@phi
        V+=chi[k].conjugate()*np.kron(np.outer(bell,bell.conj()),kron_all([P[k].T.conj().T]*(m-1)))
    perm=[0,1+i]+[1+j for j in range(m) if j!=i]
    inv=np.argsort(perm)
    V=V.reshape([2]*(2*m+2)).transpose(list(inv)+list(inv+m+1)).reshape(V.shape)
    assert np.linalg.norm(V.conj().T@V-np.eye(len(V)))<1e-12
    out=[]
    for r in range(4):
        O=V.conj().T@np.kron(P[r],np.eye(2**m))@V
        for labels in product(range(4),repeat=m+1):
            A=kron_all([P[k] for k in labels])
            sign=np.vdot(A,O).real/len(V)
            if abs(sign)>.99:
                assert np.linalg.norm(O-sign*A)<1e-12
                out.append((round(sign),labels)); break
        else: raise RuntimeError('No Pauli pullback')
        assert np.linalg.norm(adj(N,O)-P[r])<1e-12
    # f_j(h) uses anticommutation with X-output and Z-output pullbacks.
    f=np.zeros((m+1,4),int)
    for j in range(m+1):
        for h,U in enumerate(pauli_frame):
            a=int(np.trace(U.conj().T@P[out[3][1][j]]@U@P[out[3][1][j]]).real<0)
            b=int(np.trace(U.conj().T@P[out[1][1][j]]@U@P[out[1][1][j]]).real<0)
            f[j,h]=2*a+b
    return N,out,f

characters=np.array([[(-1)**(a*c+b*d) for c,d in frames] for a,b in frames])
def grouped(m,E,S,Nkey,i=0):
    N,pullback,frame=ideal(m,i)
    J=np.zeros((4,4,4),complex)
    for r,(sign,labels) in enumerate(pullback):
        terms=[]
        for z in range(4):
            O=[]
            for j,k in enumerate(labels):
                M=S if j==0 else Nkey
                O.append(sum(characters[z,frame[j,h]]*adj(M[h],P[k]) for h in range(4)))
            terms.append(sign*adj(N,kron_all(O)))
        # Sum of all product-teleportation branches in each decoder frame.
        O_f=np.einsum('zf,zij->fij',characters,np.array(terms))/4
        for g in range(4):
            O=sum(adj(E[e],O_f[e^g]) for e in range(4))
            J[g]+=np.kron(O.T,P[r])/4
    assert np.linalg.norm(np.trace(J.sum(axis=0).reshape(2,2,2,2),axis1=1,axis2=3)-I/2)<1e-10
    assert np.linalg.eigvalsh(J).min()>-1e-8
    return J

def fidelity(J):
    V=np.column_stack([np.kron(p.T,I)@phi for p in P])
    A=herm(V.conj().T@J@V).real
    c,b,Q=A[0,0],A[0,1:],A[1:,1:]
    e,U=np.linalg.eigh(Q)
    assert e.min()>-1e-8
    e=np.maximum(e,0); g=U.T@b
    z=np.divide(-g,e,out=np.zeros_like(g),where=e>1e-14)
    if np.linalg.norm(z)>1 or np.linalg.norm(g[e<=1e-14])>1e-14:
        low=1e-16
        f=lambda x: np.linalg.norm(g/(e+x))-1
        z=-g/(e+(brentq(f,low,max(1,2*np.linalg.norm(g)),xtol=1e-15) if f(low)>0 else low))
    r=U@z
    return c+2*b@r+r@Q@r

def entropy(J):
    e=np.linalg.eigvalsh(herm(J))
    assert e.min()>-1e-8
    e=np.maximum(e,0)
    return -np.sum(xlogy(e,e))/np.log(2)

def physical_metrics(J,grid):
    Gram=grid.physical_gram()
    G=sqrt_psd(Gram)
    Jfull=np.zeros((16,16),complex); Jcomp=np.zeros((4,4),complex)
    for g,(a,b) in enumerate(frames):
        W=np.kron(I,G[:,2*g:2*g+2])
        C=np.kron(I,grid.displacement(a,b))
        Jfull+=W@J[g]@W.conj().T
        Jcomp+=C@J[g]@C.conj().T
    assert abs(np.trace(Jfull)-1)<1e-10
    out=np.trace(Jfull.reshape(2,8,2,8),axis1=0,axis2=2)
    return fidelity(Jcomp), entropy(out)-entropy(Jfull)

def calculate(delta,m,eta_s=1,eta_n=1,amplified=False,cutoff=61,i=0):
    grid=Grid(delta)
    E=instruments(grid,cutoff=cutoff)
    S=E if eta_s==1 else instruments(grid,eta_s,amplified,cutoff)
    N=E if eta_n==1 else instruments(grid,eta_n,amplified,cutoff)
    return physical_metrics(grouped(m,E,S,N,i),grid)

def main(out=None):
    out=Path(out) if out is not None else Path(__file__).resolve().parents[1]/"data"
    out.mkdir(parents=True,exist_ok=True)
    with threadpool_limits(limits=2):
        rows=[]
        for delta in [.10,.20,.30]:
            grid=Grid(delta)
            E=instruments(grid)
            for m in (2,3,4):
                f,ic=physical_metrics(grouped(m,E,E,E),grid)
                rows.append([delta,m,f,ic])
                print('Table I',rows[-1],flush=True)
        np.savetxt(out/'Table1_Gaussian_lossless.csv',rows,delimiter=',',header='delta,m,fidelity,Ic',comments='')
        rows=[]; grid=Grid(.2); E=instruments(grid)
        for x in (0,.1,.5,1,2,5):
            eta=10**(-.02*x)
            for amp in (False,True):
                M=E if x==0 else instruments(grid,eta,amp)
                for m in (2,3,4):
                    f,ic=physical_metrics(grouped(m,E,M,M),grid)
                    dr=(1+3*eta**(m+1))/4
                    rows.append([x,m,int(amp),f,ic,dr])
                    print('Fig4',rows[-1],flush=True)
        np.savetxt(out/'Figure7_Gaussian_loss.csv',rows,delimiter=',',header='distance_km,m,amplified,fidelity,Ic,dual_rail',comments='')
        for s,n in [(10**(-.04),1),(1,10**(-.04))]:
            print('2 km separate',s,n,calculate(.2,2,s,n),flush=True)
if __name__=='__main__':
    main()
