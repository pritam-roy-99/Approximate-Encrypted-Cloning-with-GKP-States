"""Create the two numerical figures of the current manuscript from computed data."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MultipleLocator

ROOT=Path(__file__).resolve().parents[1]
COLORS=('#0072B2','#D55E00','#009E73')
MARKERS=('o','s','^')
MS=(2,3,4)
def setup():
    plt.rcParams.update({'font.family':'serif','mathtext.fontset':'stix','font.size':9,
        'axes.labelsize':9,'axes.titlesize':10,'axes.linewidth':.7,'pdf.fonttype':42,
        'legend.fontsize':8,'xtick.labelsize':8,'ytick.labelsize':8})
def style(ax):
    ax.grid(alpha=.23,linewidth=.5)
    ax.tick_params(which='both',direction='in',top=True,right=True,length=3,width=.6)
    ax.minorticks_on()

def figure2(data_dir=ROOT/'data',out=ROOT/'figures'):
    setup()
    f=np.load(data_dir/'Figure2a_recovery_data.npz')
    b=np.load(data_dir/'Figure2b_concealment_data.npz')
    c=np.load(data_dir/'Figure2c_coherent_information_data.npz')
    x=f['delta']; F=f['fidelity']; mid=b['concealment']; upper=b['upper']; lower=2*mid-upper
    Ic,FC,Lc=c['coherent'].transpose(2,0,1)
    np.testing.assert_allclose(x,b['delta'],atol=1e-12)
    np.testing.assert_allclose(x,c['delta'],atol=1e-12)
    np.testing.assert_allclose(F,FC,atol=2e-8,rtol=0)
    assert np.all(Ic>=Lc-1e-7) and np.all(upper>=lower-1e-12)
    sample=np.arange(0,len(x),2) # 0.10, 0.12, ..., 0.30, as in VI F
    assert np.allclose(x[sample],np.arange(.1,.301,.02))
    xx=x[sample]
    fig,axes=plt.subplots(1,3,figsize=(10.8,3.15),layout='constrained')
    for j,(m,col,mark) in enumerate(zip(MS,COLORS,MARKERS)):
        opts=dict(color=col,marker=mark,ms=3.6,lw=1.6,label=f'$m={m}$')
        axes[0].plot(xx,F[j,sample],**opts)
        axes[1].fill_between(xx,lower[j,sample],upper[j,sample],color=col,alpha=.18,lw=0)
        axes[1].plot(xx,mid[j,sample],**opts)
        axes[2].fill_between(xx,Lc[j,sample],Ic[j,sample],color=col,alpha=.17,lw=0)
        axes[2].plot(xx,Ic[j,sample],**opts)
    for ax,title,y in zip(axes,('(a) Recovery fidelity','(b) Concealment error','(c) Coherent information'),
            (r'$F_{\rm rec}^{\rm wc}(\Delta,m)$',r'$\varepsilon_{\rm sec}(\Delta,m)$','Coherent information (bits)')):
        style(ax); ax.set_title(title,loc='left',fontweight='bold'); ax.set_ylabel(y)
        ax.set_xlabel(r'Finite-energy parameter $\Delta$')
        ax.set_xlim(.095,.305); ax.set_xticks([.10,.15,.20,.25,.30])
    axes[0].set_ylim(.70,1.012); axes[0].axhline(1,ls=':',lw=.8,color='.4')
    axes[0].legend(loc='lower left',frameon=True)
    axes[1].set_ylim(0,.073)
    axes[2].axhline(0,ls=':',lw=.8,color='.4')
    axes[2].legend(handles=[Line2D([],[],color='.3',label=r'Exact $I_c$'),
                             Patch(facecolor='.6',alpha=.22,label=r'Gap to lower bound $L_c$')],loc='lower left')
    out.mkdir(parents=True,exist_ok=True)
    fig.savefig(out/'Figure2_GKP_performance.pdf',bbox_inches='tight')
    plt.close(fig)
    for name,indices in [('Figure2_GKP_performance.csv',sample),('Figure2_all_evaluated_points.csv',range(len(x)))]:
        rows=[]
        for j,m in enumerate(MS):
            for k in indices: rows.append((m,x[k],F[j,k],lower[j,k],upper[j,k],mid[j,k],Ic[j,k],Lc[j,k]))
        np.savetxt(data_dir/name,rows,delimiter=',',
                   header='m,delta,fidelity,concealment_lower,concealment_upper,concealment_midpoint,Ic_bits,Lc_bits',comments='')

def figure7(data_dir=ROOT/'data',out=ROOT/'figures'):
    setup()
    d=np.genfromtxt(data_dir/'Figure7_Gaussian_loss.csv',delimiter=',',names=True)
    fig,axes=plt.subplots(2,1,figsize=(4.0,5.0),sharex=True,layout='constrained')
    colors=('#0072B2','#CC0033','#009E73')
    for m,col in zip(MS,colors):
        for amp in (0,1):
            a=d[(d['m']==m)&(d['amplified']==amp)]
            a=np.sort(a,order='distance_km')
            assert len(a)==6
            for ax,key in zip(axes,('fidelity','Ic')):
                ax.plot(a['distance_km'],a[key],ls='--' if amp else '-',color=col,
                        marker='o',ms=2.7,lw=1.25)
        x=np.linspace(0,5,201)
        axes[0].plot(x,(1+3*10**(-.02*x*(m+1)))/4,color=col,ls=':',lw=1.6)
    for ax in axes: style(ax); ax.set_xlim(0,5)
    axes[0].set_ylabel('Worst-case recovery fidelity')
    axes[0].set_ylim(.35,1.03)
    axes[1].set_ylabel(r'$I_c$ (bits)'); axes[1].set_ylim(-1.03,1.03)
    axes[1].axhline(0,color='.5',lw=.6)
    axes[1].set_xlabel('Distance (km)')
    m_handles=[Line2D([],[],color=col,marker='o',ms=3,label=f'$m={m}$') for m,col in zip(MS,colors)]
    method_handles=[Line2D([],[],color='.2',ls=ls,label=lab) for ls,lab in
                    [('-','GKP: pure loss'),('--','GKP: amplified'),(':','Dual-rail benchmark')]]
    axes[0].legend(handles=m_handles,loc='lower left',ncol=3,frameon=False)
    axes[1].legend(handles=method_handles,loc='lower left',frameon=True,fontsize=7)
    out.mkdir(parents=True,exist_ok=True)
    fig.savefig(out/'Figure7_Gaussian_loss_comparison.pdf',bbox_inches='tight')
    plt.close(fig)

if __name__=='__main__':
    figure2()
    figure7()
