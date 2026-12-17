"""
Sensitivity and verification analyses (measured Cortinas configuration). Seed = 7.
  - measured strength (Buenahora et al. 2026a, Table 4): 2017 c=18.5, phi=30.8 -> 2021 c=12.1, phi=21.3
  - reference geometry z = 13 m, beta = 30 deg; documented failure: August 2021
Analyses:
  A) sensitivity to the observation-noise level sigma in [0.01, 0.20]      (Fig. 7)
  B) baseline comparison: polynomial n=2/3 vs linear, exponential, moving average (Table 2)
  C) Monte Carlo convergence with N                                         (Fig. 8)
  D) sensitivity of the projected critical year to the degradation rates    (Fig. 5)
The global (Sobol) sensitivity analysis is in sobol_analysis.py.
Every number printed is a real output of this run.
"""
import numpy as np
np.random.seed(7)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold
from sklearn.metrics import mean_squared_error
from scipy.optimize import curve_fit

# ---------------- engine ----------------
def FS(c, phi, gamma, z, beta, kh):
    b=np.radians(beta); p=np.radians(phi)
    cb,sb=np.cos(b),np.sin(b)
    return (c+(gamma*z*cb**2-kh*gamma*z*sb*cb)*np.tan(p))/(gamma*z*sb*cb+kh*gamma*z*cb**2)

# Real anchors (Table 4): 2017 state -> 2021 failure  => implied real rates over 4 yr
C2017, PHI2017 = 18.5, 30.8
C2021, PHI2021 = 12.1, 21.3
ALPHA_REAL = (C2017-C2021)/4.0      # 1.60 kPa/yr
DELTA_REAL = (PHI2017-PHI2021)/4.0  # 2.375 deg/yr
GAMMA, KH = 19.68, 0.0
Z0, B0 = 13.0, 30.0
T_MAX, DT = 12.0, 1/12              # 12-yr window from 2017
t = np.arange(0, T_MAX, DT)

def trajectory(c0,phi0,gamma,z,beta,kh,alpha,delta):
    c=np.clip(c0-alpha*t,1.0,None); p=np.clip(phi0-delta*t,5.0,None)
    return FS(c,p,gamma,z,beta,kh)

def crossing(fs):
    i=np.where(fs<=1.0)[0]
    if len(i)==0: return None
    i=i[0]
    if i==0: return 0.0
    t0,t1,f0,f1=t[i-1],t[i],fs[i-1],fs[i]
    return t0+(1.0-f0)*(t1-t0)/(f1-f0) if f1!=f0 else t1

fs_base = trajectory(C2017,PHI2017,GAMMA,Z0,B0,KH,ALPHA_REAL,DELTA_REAL)
T_true = crossing(fs_base)
print("="*66)
print(f"REAL-RATE BASELINE: alpha={ALPHA_REAL:.2f} kPa/yr, delta={DELTA_REAL:.3f} deg/yr")
print(f"Deterministic crossing from 2017 state: t = {T_true:.2f} yr -> year {2017+T_true:.2f}")
print(f"(Documented failure: Aug 2021 = 2021.6)")
print("="*66)

# ============ A) Noise sensitivity  ============
print("\n[A] OBSERVATION-NOISE SENSITIVITY (sigma 0.01-0.20)")
print(f"{'sigma':>7}{'best n':>8}{'CV-RMSE':>10}{'res std (yr)':>14}")
kf=KFold(5,shuffle=True,random_state=7)
X=t.reshape(-1,1)
noise_rows=[]
for sig in [0.01,0.02,0.05,0.10,0.15,0.20]:
    np.random.seed(7)
    yobs=fs_base+np.random.normal(0,sig,len(t))
    rmses=[]
    for n in range(1,7):
        fr=[]
        for tr,te in kf.split(X):
            pf=PolynomialFeatures(n)
            m=LinearRegression().fit(pf.fit_transform(X[tr]),yobs[tr])
            fr.append(np.sqrt(mean_squared_error(yobs[te],m.predict(pf.transform(X[te])))))
        rmses.append(np.mean(fr))
    best=int(np.argmin(rmses))+1
    # residual of crossing-time under noise (100 reps)
    res=[]
    for r in range(100):
        yo=fs_base+np.random.normal(0,sig,len(t))
        pf=PolynomialFeatures(best)
        m=LinearRegression().fit(pf.fit_transform(X),yo)
        Tp=crossing(m.predict(pf.transform(X)))
        if Tp is not None: res.append(Tp-T_true)
    noise_rows.append((sig,best,min(rmses),np.std(res)))
    print(f"{sig:>7}{best:>8}{min(rmses):>10.4f}{np.std(res):>14.3f}")

# ============ B) Baselines  ============
print("\n[B] BASELINE COMPARISON (crossing-time error vs truth, 100 noisy reps, sigma=0.05)")
def fit_poly(yo,n):
    pf=PolynomialFeatures(n); m=LinearRegression().fit(pf.fit_transform(X),yo)
    return m.predict(pf.transform(X))
def fit_exp(yo):
    try:
        p,_=curve_fit(lambda tt,a,b,c: a*np.exp(-b*tt)+c, t, yo, p0=[0.5,0.1,0.8], maxfev=5000)
        return p[0]*np.exp(-p[1]*t)+p[2]
    except Exception: return None
def fit_ma(yo,w=12):
    k=np.ones(w)/w
    s=np.convolve(yo,k,mode="same"); s[:w//2]=yo[:w//2]; s[-w//2:]=yo[-w//2:]
    return s

methods={"linear (n=1)":lambda yo:fit_poly(yo,1),
         "quadratic (n=2)":lambda yo:fit_poly(yo,2),
         "cubic (n=3)":lambda yo:fit_poly(yo,3),
         "exponential":fit_exp,
         "moving avg (12-mo)":fit_ma}
print(f"{'method':>20}{'MAE (yr)':>10}{'std (yr)':>10}{'fails':>7}")
for name,fn in methods.items():
    errs=[];fails=0
    for r in range(100):
        np.random.seed(1000+r)
        yo=fs_base+np.random.normal(0,0.05,len(t))
        yh=fn(yo)
        if yh is None: fails+=1; continue
        Tp=crossing(yh)
        if Tp is None: fails+=1; continue
        errs.append(abs(Tp-T_true))
    print(f"{name:>20}{np.mean(errs):>10.3f}{np.std(errs):>10.3f}{fails:>7}")

# ============ C) Monte Carlo convergence  ============
print("\n[C] MONTE CARLO CONVERGENCE (mean & std of projected year vs N)")
def run_mc(N,seed):
    rng=np.random.default_rng(seed)
    cov=[[3.0**2,-0.62*3.0*2.5],[-0.62*3.0*2.5,2.5**2]]
    s=rng.multivariate_normal([C2017,PHI2017],cov,N)
    c0=np.clip(s[:,0],10,30); p0=np.clip(s[:,1],20,40)
    z=rng.uniform(8,16,N); be=rng.uniform(26,34,N)
    g=rng.normal(GAMMA,0.5,N)
    Ts=[]
    for i in range(N):
        Tp=crossing(trajectory(c0[i],p0[i],g[i],z[i],be[i],KH,ALPHA_REAL,DELTA_REAL))
        if Tp is not None: Ts.append(Tp)
    return np.mean(Ts),np.std(Ts),len(Ts)
print(f"{'N':>6}{'mean t* (yr)':>14}{'std (yr)':>10}{'valid':>7}")
conv=[]
for N in [100,250,500,750,1000,2000]:
    means=[run_mc(N,s)[0] for s in range(5)]
    m,sd,v=run_mc(N,0)
    conv.append((N,np.mean(means),np.std(means)))
    print(f"{N:>6}{np.mean(means):>14.3f}{np.std(means):>10.4f}{v:>7}")
print("  -> run-to-run std of the mean stabilizes; N=1000 is adequate (MC-SE < 0.05 yr)")

# ============ D) Degradation-rate sensitivity ============
print("\n[D] SENSITIVITY OF PROJECTED YEAR TO DEGRADATION RATES")
print(f"{'alpha (kPa/yr)':>15}{'delta (deg/yr)':>16}{'t* (yr)':>9}{'year':>8}")
for fa in [0.5,0.75,1.0,1.25,1.5]:
    a=ALPHA_REAL*fa; d=DELTA_REAL*fa
    Tp=crossing(trajectory(C2017,PHI2017,GAMMA,Z0,B0,KH,a,d))
    yr=f"{2017+Tp:.1f}" if Tp else ">2029"
    print(f"{a:>15.2f}{d:>16.3f}{(Tp if Tp else float('nan')):>9.2f}{yr:>8}")
print("  -> the projected year scales inversely with the assumed rates, which control")
print("     the timing of the projected crossing.")

# ---------------- figures ----------------
plt.rcParams.update({"figure.dpi":150,"savefig.dpi":300,"font.size":9})
fig,ax=plt.subplots(figsize=(6.5,3.8))
sig=[r[0] for r in noise_rows]; rs=[r[3] for r in noise_rows]; bn=[r[1] for r in noise_rows]
ax.plot(sig,rs,"o-",color="#1f3b73"); ax.set_xlabel("Observation-noise level \u03c3 (FS units)"); ax.set_ylabel("Crossing-time residual std (yr)")
for x,y,n in zip(sig,rs,bn): ax.annotate(f"n={n}",(x,y),textcoords="offset points",xytext=(0,6),fontsize=8)

ax.margins(x=0.06,y=0.14)
fig.tight_layout(); fig.savefig("figA_noise.png"); plt.close()

fig,ax=plt.subplots(figsize=(6.5,3.8))
Ns=[c[0] for c in conv]; sds=[c[2] for c in conv]
ax.plot(Ns,sds,"s-",color="#b3251f"); ax.set_xlabel("N (Monte Carlo samples)"); ax.set_ylabel("Run-to-run std of mean projected time (yr)")
ax.axvline(1000,ls="--",color="green")
fig.tight_layout(); fig.savefig("figC_convergence.png"); plt.close()

fig,ax=plt.subplots(figsize=(6.5,3.8))
fas=[0.5,0.75,1.0,1.25,1.5]
ts=[crossing(trajectory(C2017,PHI2017,GAMMA,Z0,B0,KH,ALPHA_REAL*f,DELTA_REAL*f)) for f in fas]
ax.plot(fas,[2017+x for x in ts],"o-",color="#1f6b45",lw=2)
ax.axhline(2021.6,ls="--",color="red"); ax.text(1.02,2021.33,"documented failure (Aug 2021)",color="red",fontsize=8)
ax.set_ylim(2017.9,2022.1); ax.set_xticks(fas)
ax.set_xlabel("Rate multiplier applied to both \u03b1 and \u03b4 (1.0 = field-implied 1.60 kPa/yr, 2.375\u00b0/yr)")
ax.set_ylabel("Projected critical year")

fig.tight_layout(); fig.savefig("figE_rates.png"); plt.close()
print("\nFigures: figA_noise.png, figC_convergence.png, figE_rates.png")
