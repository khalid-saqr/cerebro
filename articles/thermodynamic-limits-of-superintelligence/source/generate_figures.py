"""Regenerate all original scientific figures and conceptual cover.
Python 3, Matplotlib 3.10, NumPy, Pillow; no external data or network required.
All powers in TW unless otherwise stated. Benchmarks use the cited source values
and explicitly rounded reference values in article.md.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, FancyArrowPatch, Arc
from matplotlib.ticker import LogLocator, FuncFormatter
import numpy as np

OUT=Path(__file__).resolve().parents[1]/"figures"
OUT.mkdir(exist_ok=True)
BG="#f6f4ee"; INK="#202b32"; MUT="#52606b"; GRID="#d5d9d7"
BLUE="#315d84"; TEAL="#267c71"; RED="#a34b36"; GOLD="#a6792f"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":12,"axes.labelsize":12,
    "axes.titlesize":17,"axes.titleweight":"bold","axes.edgecolor":MUT,
    "axes.labelcolor":INK,"xtick.color":MUT,"ytick.color":MUT,
    "text.color":INK,"figure.facecolor":BG,"axes.facecolor":BG,
    "savefig.facecolor":BG,"axes.spines.top":False,"axes.spines.right":False})
P0=485/8760
P2030=950/8760
BRAIN=8.232e9*20/1e12
ELEC=31800/8760
PRIMARY=592e18/(365*86400)/1e12
AREA=5.10e14; HEAT=AREA/1e12; DOUBLE=HEAT*3.93; SOLAR=121500
BENCH=[("Global electricity",ELEC),("Global energy supply",PRIMARY),
       ("+1 W/m²",HEAT),("+3.93 W/m²",DOUBLE),("Absorbed sunlight",SOLAR)]
def save(fig,name):
    fig.savefig(OUT/name,dpi=160,pil_kwargs={"optimize":True})
    plt.close(fig)
def axes(title,ylabel=None,xlabel=None,sz=(8,4.5)):
    fig,ax=plt.subplots(figsize=sz,layout="constrained")
    ax.set_title(title,loc="left",pad=15)
    if ylabel: ax.set_ylabel(ylabel)
    if xlabel: ax.set_xlabel(xlabel)
    ax.grid(axis="y",color=GRID,linewidth=.7); ax.set_axisbelow(True)
    return fig,ax
def diagram(title,w=8,h=4.5):
    fig,ax=plt.subplots(figsize=(w,h),layout="constrained")
    ax.set_title(title,loc="left",pad=14);ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis("off")
    return fig,ax
def arrow(ax,a,b,color=INK):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=18,
        linewidth=2.3,color=color))
def block(ax,xy,wh,text,color):
    x,y=xy;w,h=wh
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.015,rounding_size=0.015",
        facecolor=color,edgecolor=color,alpha=.12))
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.015,rounding_size=0.015",
        facecolor="none",edgecolor=color,linewidth=1.4))
    ax.text(x+w/2,y+h/2,text,ha="center",va="center",fontsize=12,color=INK,linespacing=1.5)

fig,ax=axes("The physical implication of logarithmic scaling","Relative resource, C/C₀","Normalised hypothetical intelligence increase, (I − I₀)/a")
x=np.linspace(0,4.5,301);ax.plot(x,np.exp(x),color=RED,lw=2.8)
for i in range(5): ax.scatter(i,np.exp(i),color=RED,s=20,zorder=4)
ax.set(xlim=(0,4.5),ylim=(0,100));ax.text(2.15,77,"C/C₀ = exp[(I − I₀)/a]",color=RED,fontsize=12)
save(fig,"scaling-doctrine.png")

fig,ax=axes("Biological intelligence vs. industrial computing",xlabel="Average power (GW)",sz=(8,3.8))
ax.set_title("",loc="left");fig.suptitle("Biological intelligence and industrial computing",fontsize=16,fontweight="bold",x=.02,ha="left")
vals=np.array([P0,P2030,BRAIN])*1000
labels=["Global data centres, 2025","Data centres, 2030 (projected)","All human brains (estimate)"]
ax.barh(labels,vals,color=[BLUE,BLUE,TEAL],height=.5);ax.invert_yaxis()
ax.set_xlim(0,190);ax.grid(axis="x",color=GRID,lw=.7);ax.grid(axis="y",visible=False)
for i,v in enumerate(vals): ax.text(v+3,i,f"{v:.1f}",va="center",fontweight="bold")
save(fig,"species-computation.png")

fig,ax=diagram("Earth as a thermodynamic control volume",8,4.6)
# Schematic planet and atmospheric control surface (conceptual; no geography).
center=(.50,.52);ax.add_patch(Circle(center,.19,transform=ax.transAxes,color=BLUE,alpha=.14))
# Equal-scale drawing area is established by using an ellipse in axes units.
from matplotlib.patches import Ellipse
ax.patches[-1].remove()
ax.add_patch(Ellipse(center,.28,.49,facecolor="#3e718c",edgecolor="none"))
ax.add_patch(Ellipse(center,.32,.56,facecolor="none",edgecolor=BLUE,linestyle="--",lw=1.5))
for yy in [.40,.52,.64]:
    arrow(ax,(.05,yy),(.32,yy),GOLD);arrow(ax,(.68,yy),(.95,yy),RED)
ax.text(.05,.79,"Absorbed sunlight\n≈ 121,500 TW",color=GOLD,fontweight="bold",ha="left")
ax.text(.95,.79,"Outgoing thermal radiation\nAσTₑ⁴",color=RED,fontweight="bold",ha="right")
ax.text(.5,.52,"EARTH",ha="center",va="center",color="white",fontweight="bold")
arrow(ax,(.50,.06),(.50,.22),RED);ax.text(.50,.02,"Net additional energy input",ha="center",va="top",color=RED)
ax.text(.50,.90,"Earth-system boundary",ha="center",color=MUT)
save(fig,"earth-energy-balance.png")

fig,ax=axes("The terrestrial energy hierarchy",xlabel="Continuous power (TW; logarithmic)",sz=(8.6,5.5))
vals=[P0,BRAIN,ELEC,PRIMARY,HEAT,DOUBLE,SOLAR]
labels=["Global data centres, 2025","All human brains","Global electricity, 2025","Global energy supply, 2024","+1 W/m² net heat","+3.93 W/m² net heat","Absorbed solar power"]
ax.barh(labels,np.array(vals)-.01,left=.01,color=[BLUE,TEAL,BLUE,BLUE,GOLD,RED,BLUE],height=.6)
ax.invert_yaxis();ax.set_xscale("log");ax.set_xlim(.01,1e6)
ax.set_xticks([.01,1,100,10000,1000000],["0.01","1","100","10,000","1,000,000"])
ax.grid(axis="x",color=GRID,lw=.7);ax.grid(axis="y",visible=False)
for i,v in enumerate(vals):
    txt=f"{v*1000:.1f} GW" if v<1 else (f"{v:.2f} TW" if v<10 else f"{v:,.1f} TW" if v<100 else f"{v:,.0f} TW")
    ax.text(v*1.10,i,txt,va="center",fontsize=10,fontweight="bold")
save(fig,"terrestrial-energy-hierarchy.png")

fig,(ax,tax)=plt.subplots(2,1,figsize=(8.8,6.7),gridspec_kw={"height_ratios":[3.5,1.35]},layout="constrained")
ax.set_title("Exponential computational power growth",loc="left",pad=12)
t=np.linspace(0,46,301);ax.plot(2025+t,P0*2**(t/2),color=BLUE,lw=2.7,label="Two-year doubling experiment")
ax.set_yscale("log");ax.set_ylim(.02,1e6);ax.set_xlim(2025,2071)
ax.set_ylabel("Power (TW; logarithmic)");ax.set_xlabel("Calendar year")
ax.grid(axis="y",color=GRID,lw=.6);ax.legend(loc="upper left",frameon=False,fontsize=10)
for j,(name,v) in enumerate(BENCH):
    year=2025+2*np.log2(v/P0);c=[MUT,MUT,GOLD,RED,TEAL][j]
    ax.axhline(v,ls="--",lw=1,color=c,alpha=.8);ax.scatter(year,v,s=40,color=c,zorder=5)
    ax.text(2025.45,v*1.12,name,color=c,fontsize=9,va="bottom")
tax.axis("off")
tax.text(0,1,"Intersection with fixed benchmark",fontweight="bold",transform=tax.transAxes,va="top")
for j,(name,v) in enumerate(BENCH):
    yy=.79-j*.17
    tax.text(0,yy,name,transform=tax.transAxes,fontsize=10,va="center")
    tax.text(.71,yy,f"{v:,.2f} TW" if v<100 else f"{v:,.0f} TW",ha="right",transform=tax.transAxes,fontsize=10,va="center")
    tax.text(1,yy,str(round(2025+2*np.log2(v/P0))),ha="right",transform=tax.transAxes,fontsize=10,fontweight="bold",va="center")
save(fig,"planetary-scaling.png")

fig,ax=axes("Three energetic regimes of computational scaling","Relative power, P/P₀","Normalised time")
t=np.linspace(0,1,301)
for k,c,s in [(1,RED,"α > β"),(0,MUT,"α = β"),(-1,TEAL,"α < β")]:
    ax.plot(t,np.exp(k*t),lw=2.7,color=c,label=s)
ax.legend(frameon=False,loc="upper left");ax.set_ylim(0,3)
save(fig,"efficiency-regimes.png")

fig,ax=diagram("Quantum information erasure and heat rejection",8,5.2)
block(ax,(.25,.75),(.50,.17),"Cryogenic quantum memory\nCold reservoir T_c",BLUE)
block(ax,(.30,.42),(.40,.15),"Ideal refrigerator",MUT)
block(ax,(.21,.04),(.58,.22),"External thermal reservoir\nWarm temperature T_h\nQ_h ≥ k_B T_h ln 2",RED)
arrow(ax,(.50,.73),(.50,.59),BLUE);ax.text(.53,.66,"Q_c",color=BLUE,va="center")
arrow(ax,(.03,.495),(.28,.495),MUT);ax.text(.055,.54,"Work input",color=MUT,fontsize=11)
arrow(ax,(.50,.40),(.50,.28),RED);ax.text(.53,.34,"Q_h",color=RED,va="center")
save(fig,"quantum-heat-rejection.png")

# Original conceptual cover: finite planet, computation and radiative balance.
# No quantitative measurements are encoded in this artwork.
fig,ax=plt.subplots(figsize=(10,5.25));fig.patch.set_facecolor("#14252e")
ax.set_facecolor("#14252e");ax.set_xlim(-1.9,1.9);ax.set_ylim(-1,1);ax.axis("off");fig.subplots_adjust(0,0,1,1)
for r in np.linspace(.64,.91,10):
    ax.add_patch(Circle((0,0),r,fill=False,edgecolor="#c3a570",alpha=.14,lw=.6))
ax.add_patch(Circle((0,0),.60,facecolor="#213e4a",edgecolor="#d7bc86",lw=1.3))
for v in np.linspace(-.5,.5,13):
    length=np.sqrt(.59**2-v**2)
    ax.plot([-length,length],[v,v],color="#8abbc3",lw=.55,alpha=.55)
    ax.plot([v,v],[-length,length],color="#8abbc3",lw=.55,alpha=.55)
for side in [-1,1]:
    for i in range(9):
        yy=(i-4)*.11;xx=side*(.60+(.12*i% .27))
        ax.plot([xx,side*1.35,side*1.58],[yy,yy,yy+(.08 if i%2 else -.08)],color="#d7bc86",lw=.6,alpha=.65)
        ax.scatter(side*1.58,yy+(.08 if i%2 else -.08),s=7,color="#d7bc86")
fig.savefig(OUT/"cover.webp",dpi=160,facecolor="#14252e",pil_kwargs={"quality":90,"method":6});plt.close(fig)
