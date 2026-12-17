"""
Fig. 1 - measured evolution of the colluvial sliding layer across the four campaigns.
Deterministic (no random numbers). Values are the published measurements:
  c', phi' : consolidated-drained direct shear (Buenahora et al. 2026a, Table 4)
  Ks       : permeability tests                (Buenahora et al. 2026a, Table 5)
Points are joined by straight segments only to guide the eye; nothing is interpolated.
"""
import csv
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

rows=list(csv.DictReader(open("cortinas_campaign_data.csv")))
yrs=[int(r["year"]) for r in rows]
c=[float(r["cohesion_kPa"]) for r in rows]; phi=[float(r["friction_deg"]) for r in rows]
ks=[float(r["ks_m_per_s"]) for r in rows]

plt.rcParams.update({"figure.dpi":150,"savefig.dpi":300,"font.size":8})
fig,axs=plt.subplots(1,3,figsize=(6.85,2.6))
def sci(v):
    m,e=f"{v:.1e}".split("e"); return f"{m}\u00d710$^{{{int(e)}}}$"
panels=[(c,"c\u2032 (kPa)","#1f6b45","o",lambda v:f"{v:.1f}",False),
        (phi,"\u03c6\u2032 (\u00b0)","#b8860b","s",lambda v:f"{v:.1f}",False),
        (ks,"K$_s$ (m/s)","#1f3b73","^",sci,True)]
offs=[[(9,4),(-14,-4),(15,-9),(0,7)],[(9,4),(-14,-4),(16,-9),(0,7)],[(21,3),(-18,4),(17,4),(-2,-12)]]
for ax,(v,lab,col,mk,fmt,log),tag,of in zip(axs,panels,"abc",offs):
    ax.plot(yrs,v,marker=mk,ls="-",color=col,lw=1.4,ms=5)
    ax.axvline(2021.6,color="#b3251f",ls="--",lw=1)
    if log: ax.set_yscale("log"); ax.set_ylim(1e-7,1.6e-6)
    else:
        lo,hi=min(v),max(v); ax.set_ylim(lo-0.18*(hi-lo),hi+0.22*(hi-lo))
    for x,y,o in zip(yrs,v,of):
        ax.annotate(fmt(y),(x,y),textcoords="offset points",xytext=o,ha="center",fontsize=7)
    ax.set_xticks(yrs); ax.set_xticklabels([str(y) for y in yrs],fontsize=7); ax.set_xlim(2015.6,2026.4)
    ax.set_xlabel("Campaign year"); ax.set_ylabel(lab)
    ax.set_title(tag,loc="left",fontweight="bold",fontsize=9,pad=3)
    ax.grid(alpha=.25,lw=.5)
fig.tight_layout(w_pad=1.0); fig.savefig("fig_field_evidence.png"); plt.close()
print("fig_field_evidence.png written")
