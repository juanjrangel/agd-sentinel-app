"""
Supplementary internal-verification analyses (Online Resource 1). Seed = 2026.
Measured Cortinas configuration, identical to the main analyses:
  2017 state c' = 18.5 kPa, phi' = 30.8 deg; field-implied rates 1.60 kPa/yr and 2.375 deg/yr;
  reference geometry z = 13 m, beta = 30 deg; unit weight 19.68 kN/m3; static (kh = 0).
  S1  cross-validated surrogate-degree selection on the calibrated trajectory (5-fold CV)
  S2  surrogate-to-engine crossing-time residual over 1000 correlated Monte Carlo realizations
  S3  depth sweep over the sampled range z in [8, 16] m (method-behaviour test)
These quantify surrogate-to-engine fidelity only; they are not evidence of predictive skill.
"""
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold

SEED=2026; rng=np.random.default_rng(SEED)
C0,PHI0,ALPHA,DELTA,GAMMA,KH=18.5,30.8,1.60,2.375,19.68,0.0
SC,SP,RHO,SIGMA=3.0,2.5,-0.62,0.05
T_MAX,DT=12.0,1/12; t=np.arange(0,T_MAX,DT); X=t.reshape(-1,1)

def FS(c,phi,gamma,z,beta,kh=KH):
    b=np.radians(beta); p=np.radians(phi); cb,sb=np.cos(b),np.sin(b)
    return (c+(gamma*z*cb**2-kh*gamma*z*sb*cb)*np.tan(p))/(gamma*z*sb*cb+kh*gamma*z*cb**2)
def traj(c0,p0,g,z,b):
    return FS(np.clip(c0-ALPHA*t,1,None),np.clip(p0-DELTA*t,5,None),g,z,b)
def cross(fs):
    i=np.where(fs<=1.0)[0]
    if len(i)==0: return None
    i=i[0]
    if i==0: return 0.0
    t0,t1,f0,f1=t[i-1],t[i],fs[i-1],fs[i]
    return t0+(1-f0)*(t1-t0)/(f1-f0) if f1!=f0 else t1
pf2=PolynomialFeatures(2)
def surrogate_cross(fs_noisy):
    m=LinearRegression().fit(pf2.fit_transform(X),fs_noisy)
    return cross(m.predict(pf2.transform(X)))

plt.rcParams.update({"figure.dpi":150,"savefig.dpi":300,"font.size":9})

# ---------------- S1: degree selection ----------------
fs0=traj(C0,PHI0,GAMMA,13,30); y=fs0+rng.normal(0,SIGMA,len(t))
kf=KFold(5,shuffle=True,random_state=SEED); rm=[]
print("[S1] 5-fold CV RMSE by polynomial degree (sigma = 0.05)")
for n in range(1,7):
    pf=PolynomialFeatures(n); e=[]
    for tr,te in kf.split(X):
        m=LinearRegression().fit(pf.fit_transform(X[tr]),y[tr])
        e.append(np.sqrt(np.mean((m.predict(pf.transform(X[te]))-y[te])**2)))
    rm.append((np.mean(e),np.std(e))); print(f"   n={n}: {rm[-1][0]:.4f} +/- {rm[-1][1]:.4f}")
best=int(np.argmin([r[0] for r in rm]))+1; print(f"   minimum at n = {best}")
fig,ax=plt.subplots(figsize=(6.2,3.6))
ax.errorbar(range(1,7),[r[0] for r in rm],yerr=[r[1] for r in rm],fmt="o-",color="#1f3b73",capsize=3)
ax.axhline(SIGMA,ls=":",color="grey",lw=1); ax.text(5.05,SIGMA*1.004,"noise level",fontsize=8,color="grey")
ax.set_xlabel("Polynomial degree n"); ax.set_ylabel("Held-out RMSE (FS units)")
fig.tight_layout(); fig.savefig("figS1_degree.png"); plt.close()

# ---------------- S2: residual over correlated Monte Carlo ----------------
N=1000
cov=[[SC**2,RHO*SC*SP],[RHO*SC*SP,SP**2]]
s=rng.multivariate_normal([C0,PHI0],cov,N)
c0s=np.clip(s[:,0],10,30); p0s=np.clip(s[:,1],20,40)
zs=rng.uniform(8,16,N); bs=rng.uniform(26,34,N); gs=rng.normal(GAMMA,0.5,N)
res=[]; zz=[]; skipped=0
for i in range(N):
    f=traj(c0s[i],p0s[i],gs[i],zs[i],bs[i]); T=cross(f)
    if T is None or T==0.0: skipped+=1; continue      # no crossing to locate inside the window
    Th=surrogate_cross(f+rng.normal(0,SIGMA,len(t)))
    if Th is None: skipped+=1; continue
    res.append(Th-T); zz.append(zs[i])
res=np.array(res); zz=np.array(zz)
print(f"[S2] residual (surrogate - engine crossing): n = {len(res)} (of {N}; {skipped} without an interior crossing)")
print(f"     mean = {res.mean():+.3f} yr, std = {res.std():.3f} yr, within +/-0.5 yr: {np.mean(np.abs(res)<=0.5)*100:.1f}%")
fig,ax=plt.subplots(figsize=(6.2,3.6))
ax.hist(res,bins=40,color="#6f9bd1",edgecolor="white"); ax.axvline(0,color="k",lw=1,ls="--")
ax.set_xlabel("Crossing-time residual, surrogate minus engine (yr)"); ax.set_ylabel("Realizations")
fig.tight_layout(); fig.savefig("figS2_residuals.png"); plt.close()

# ---------------- S3: depth sweep ----------------
edges=[8,10,12,14,16]; groups=[res[(zz>=a)&(zz<b)] for a,b in zip(edges[:-1],edges[1:])]
print("[S3] residual by failure-surface depth bin")
for (a,b),g in zip(zip(edges[:-1],edges[1:]),groups):
    q1,q3=np.percentile(g,[25,75]); print(f"   {a}-{b} m: n = {len(g)}, median = {np.median(g):+.3f}, IQR = {q3-q1:.3f} yr")
fig,ax=plt.subplots(figsize=(6.2,3.6))
ax.boxplot(groups)
ax.set_xticklabels([f"{a}\u2013{b} m\n(n = {len(g)})" for (a,b),g in zip(zip(edges[:-1],edges[1:]),groups)])
ax.axhline(0,color="k",lw=1,ls="--"); ax.set_xlabel("Failure-surface depth z"); ax.set_ylabel("Crossing-time residual (yr)")
fig.tight_layout(); fig.savefig("figS3_depth.png"); plt.close()
print("figures: figS1_degree.png, figS2_residuals.png, figS3_depth.png")
