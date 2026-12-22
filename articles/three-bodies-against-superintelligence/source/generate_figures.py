"""Reproduce article's two numerical/analytical illustrations. Requires numpy, scipy, matplotlib, pillow."""
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / 'figures'
OUT.mkdir(exist_ok=True)
BG='#111923'; FG='#f1eee7'; MUTED='#a9bdc8'; GOLD='#f2b35e'; BLUE='#7fc9db'; RED='#e99483'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'figure.facecolor':BG,'axes.facecolor':BG,'text.color':FG,'axes.labelcolor':FG,'xtick.color':MUTED,'ytick.color':MUTED,'axes.edgecolor':MUTED,'grid.color':'#40515e','savefig.facecolor':BG})
def save(fig,name):
    fig.savefig(OUT/name,dpi=150,format='webp',pil_kwargs={'quality':85,'method':6})
    plt.close(fig)
def orbit(m,p,v,t):
    m=np.array(m); count=len(m)
    def rhs(t,y):
        r=y[:2*count].reshape(count,2); vel=y[2*count:].reshape(count,2)
        a=np.zeros_like(r)
        for i in range(count):
            for j in range(count):
                if i!=j:
                    d=r[j]-r[i]; a[i]+=m[j]*d/np.linalg.norm(d)**3
        return np.r_[vel.ravel(),a.ravel()]
    s=solve_ivp(rhs,(0,t),np.r_[np.array(p).ravel(),np.array(v).ravel()],rtol=1e-10,atol=1e-12,t_eval=np.linspace(0,t,1600),method='DOP853')
    assert s.success
    return s.y[:2*count].reshape(count,2,-1)
fig,axs=plt.subplots(1,2,figsize=(10,5.1),gridspec_kw={'wspace':.17})
r2=orbit([1,1],[[-.5,0],[.5,0]],[[0,-2**-.5],[0,2**-.5]],2*np.pi/np.sqrt(2))
r3=orbit([1,1,1],[[-.97000436,.24308753],[.97000436,-.24308753],[0,0]],[[.466203685,.43236573],[.466203685,.43236573],[-.93240737,-.86473146]],6.3259)
for ax,r,label,cols in [(axs[0],r2,'TWO BODIES  /  circular orbit',[BLUE,GOLD]),(axs[1],r3,'THREE BODIES  /  figure-eight orbit',[BLUE,GOLD,RED])]:
    for k,col in enumerate(cols):
        ax.plot(*r[k],color=col,lw=2,alpha=.84)
        i=280; ax.scatter(r[k,0,i],r[k,1,i],s=85,color=col,edgecolors=FG,zorder=4)
    ax.set(xlim=(-1.18,1.18),ylim=(-.9,.9),aspect='equal'); ax.set_title(label,loc='left',fontsize=10.5,pad=9,color=FG,fontweight='bold')
    ax.set_xticks([-1,0,1]); ax.set_yticks([-.5,0,.5]); ax.grid(alpha=.25); ax.set_xlabel('x (normalised units)')
axs[0].set_ylabel('y (normalised units)')
fig.suptitle('The third body changes the mathematics',x=.075,y=.96,ha='left',fontsize=22,fontweight='bold')
fig.text(.075,.045,'Numerically integrated Newtonian trajectories; equal masses, G = 1. The figure-eight is a special regular solution.',color=MUTED,fontsize=10)
fig.subplots_adjust(left=.075,right=.97,top=.84,bottom=.17)
save(fig,'orbits.webp')

fig,ax=plt.subplots(figsize=(10,5.85))
n=np.arange(1,201)
ax.plot(n,n*np.log10(2),color=GOLD,lw=3,label='Exhaustive search: 2ⁿ')
ax.plot(n,3*np.log10(n),color=BLUE,lw=3,label='Illustrative polynomial: n³')
s=365.25*86400
for rate,col,yoff,label in [(1e12,MUTED,-5,'10¹² operations/s'),(1e15,RED,3,'10¹⁵ operations/s')]:
    logb=np.log10(rate*s); x=int(np.floor(np.log2(rate*s)))
    ax.axhline(logb,color=col,lw=1.4,ls='--')
    ax.scatter([x],[x*np.log10(2)],color=col,s=65,zorder=5)
    ax.annotate(f'{x} bits · {label}',(x,x*np.log10(2)),xytext=(x+8,logb+yoff),color=col,fontsize=11,arrowprops={'arrowstyle':'-','color':col})
ax.set(xlim=(0,200),ylim=(0,62),xlabel='Input size n (binary variables)',ylabel='Operations (logarithmic scale)')
ax.set_yticks(np.arange(0,61,10),[f'$10^{{{i}}}$' for i in range(0,61,10)])
ax.grid(alpha=.35); ax.legend(loc='upper left',frameon=False,labelcolor=FG)
fig.suptitle('A thousand times faster buys ten extra bits',x=.10,y=.96,ha='left',fontsize=22,fontweight='bold')
fig.text(.10,.045,'One-year operation budgets. Illustrative growth laws, not a runtime estimate for the three-body theorem.',color=MUTED,fontsize=10)
fig.subplots_adjust(left=.10,right=.96,bottom=.16,top=.86)
save(fig,'complexity.webp')

# The graph is a schematic of the logical reduction, not a trajectory simulation.
fig,ax=plt.subplots(figsize=(10,5.25));ax.set_xlim(0,10);ax.set_ylim(0,5.25);ax.axis('off')
fig.suptitle('One distance can answer a logical question',x=.055,y=.93,ha='left',fontsize=22,fontweight='bold')
from matplotlib.patches import FancyBboxPatch
def box(x,y,w,h,txt,edge=BLUE,fs=13):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.12,rounding_size=.15',facecolor='#1b2936',edgecolor=edge,lw=1.4))
    ax.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=fs,color=FG)
def arrow(a,b): ax.annotate('',b,a,arrowprops={'arrowstyle':'->','color':MUTED,'lw':1.8})
box(.40,2.7,2.15,1.25,'Quantified\nBoolean formula',fs=12)
box(3.17,2.7,3.20,1.25,'Encode into masses,\npositions and velocities',fs=12)
box(7.0,2.7,2.58,1.25,'Read separation\nat target time',fs=12)
arrow((2.57,3.32),(3.11,3.32)); arrow((6.4,3.32),(6.96,3.32))
ax.plot([8.29,8.29],[2.65,2.24],color=MUTED)
ax.plot([3.2,8.29],[2.24,2.24],color=MUTED)
arrow((3.2,2.24),(3.2,1.77));arrow((8.29,2.24),(8.29,1.77))
box(.65,.53,5.1,1.1,'',edge=RED);box(6.2,.53,3.45,1.1,'',edge=GOLD)
ax.text(3.2,1.42,'FALSE  /  near',ha='center',color=RED,fontweight='bold',fontsize=12)
ax.text(7.925,1.42,'TRUE  /  far',ha='center',color=GOLD,fontweight='bold',fontsize=12)
ax.scatter([3.00,3.40],[.94,.94],s=80,c=[BLUE,GOLD],edgecolors=FG);ax.scatter([6.75,9.1],[.94,.94],s=80,c=[BLUE,GOLD],edgecolors=FG)
ax.plot([3,3.4],[.94,.94],color=MUTED,ls=':');ax.plot([6.75,9.1],[.94,.94],color=MUTED,ls=':')
fig.text(.055,.05,'Schematic of Doron-Arad and Mossel’s reduction; separation distances are symbolic, not simulated data.',fontsize=10,color=MUTED)
fig.subplots_adjust(left=.04,right=.98,top=.81,bottom=.12)
save(fig,'logic.webp')
