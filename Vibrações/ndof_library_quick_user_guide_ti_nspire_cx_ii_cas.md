# `ndof` Library — Quick User Guide (TI-Nspire CX II CAS)

A practical reference for using the `ndof.tns` library to solve undamped $N$-DOF mechanical vibration problems quickly and cleanly on the TI-Nspire CX II CAS.

---

## 1. Quick Setup (Every New Problem)

1. **Create a short alias** on your Calculator page so you do not have to type `ndof\` every time:
   ```ti-basic
   libShortcut("ndof","v")
   ```
2. **Optimize the visor display & angle mode:** Go to `Doc > Settings > Document Settings`, set **`Display Digits`** to **`Float 4`** or **`Float 5`** (keeps screen outputs compact without losing internal precision), and ensure **`Angle`** is set to **`Radian`**.
3. **Clear symbolic variables** before entering symbolic matrices or force amplitudes:
   ```ti-basic
   DelVar m,k,r,f,t,w
   ```
4. **Vector input flexibility:** Anywhere a vector is required (`q0`, `dq0`, `F0`), you can enter a simple list `{a, b}`, a row matrix, or a column matrix.
5. **The `verb` (Verbose) flag:** Every function ends with `verb`:
   * **`0` or `false` (Lean):** Prints only essential exam results—ideal for the small calculator visor.
   * **`1` or `true` (Verbose):** Prints all intermediate steps, matrices, and extra checks for copying to paper.
   * *Note:* Even in Lean mode (`0`), all intermediate variables are still saved silently in memory.

---

## 2. Function Reference

### 2.1. `v.modal_s(M, K, verb)` — Symbolic Modal Analysis ($2\times 2$)
**Use when:** Your mass and stiffness matrices still contain symbols ($m$, $k$, $r$, $\ell$).

* **Inputs:**
  * `M`, `K`: $2\times 2$ symbolic mass and stiffness matrices.
  * `verb`: `0`/`false` (lean) or `1`/`true` (verbose).
* **Screen Output:**
  * **Lean (`0`):** Characteristic polynomial `CharEq=0` ($\det(\mathbf{K}-\lambda\mathbf{M})=0$), approximate `w^2` ($\omega_i^2$), approximate `w` ($\omega_i$), and approximate mode ratios `u2/u1` (with $u_1 = 1$).
  * **Verbose (`1`):** Also prints `K-lmd*M`, exact radical `w^2`, exact `w`, and exact `u2/u1`.
* **Stored Variables:** None.

---

### 2.2. `v.modal_n(M, K, verb)` — Numerical Modal Analysis ($N\times N$)
**Use when:** You have numerical `M` and `K`. **Run this first** before `livre` or `forcada` (options 1, 3, and 4), as it automatically saves `wv`, `umod`, and `phi`.

* **Inputs:**
  * `M`, `K`: Numerical $N\times N$ symmetric mass and stiffness matrices.
  * `verb`: `0`/`false` (lean) or `1`/`true` (verbose).
* **Screen Output:**
  * **Lean (`0`):**
    * `w^2 [(rad/s)^2]`: Squared natural frequencies $\{\omega_1^2, \omega_2^2, \dots\}$ sorted lowest to highest.
    * `w [rad/s]`: Natural frequencies $\{\omega_1, \omega_2, \dots\}$.
    * `U (cols, u1=1)`: Modal matrix $[U]$ (**Column $i$ = Mode $i$**), scaled so the top entry is $1$ (or max entry is $1$ if $u_1 = 0$).
    * `M_r (u1=1)`: Generalized modal masses $\mathcal{M}_r = \{u\}_r^T [m] \{u\}_r$ used to normalize $[U]$ into $[\Phi]$.
    * `Phi (cols, M-norm)`: Mass-normalized modal matrix $[\Phi]$ (**Column $i$ = $\{\phi\}_i = \{u\}_i/\sqrt{\mathcal{M}_i}$**), satisfying $[\Phi]^T [m] [\Phi] = [I]$ with the same sign orientation as $[U]$.
    * `Check PhiT*M*Phi=I: OK`: Confirms orthogonality and valid symmetric matrices.
  * **Verbose (`1`):** Also prints the numeric characteristic polynomial `CharEq (lmd=w^2)`, `M^-1*K`, `f [Hz]`, `K_r (u1=1)`, and the full $[\Phi]^T [m] [\Phi]$ and $[\Phi]^T [k] [\Phi]$ matrices.
* **Stored Variables:**
  * `wv`: List of natural frequencies $\omega_i$ (rad/s), sorted ascending.
  * `w2v`: List of squared natural frequencies $\omega_i^2$ ($\text{(rad/s)}^2$).
  * `umod`: Modal matrix $[U]$ normalized by $u_1 = 1$.
  * `phi`: Mass-normalized modal matrix $[\Phi]$.
  * `mmodv`: List of generalized modal masses $\mathcal{M}_r$ for `umod`.
  * `kmodv`: List of generalized modal stiffnesses $\mathcal{K}_r = \{u\}_r^T [k] \{u\}_r$ for `umod`.

---

### 2.3. `v.livre(U, wv, q0, dq0, verb)` — Free Vibration Response
**Use when:** Undamped free vibration from initial displacements and velocities, expressed in exam cosine-phase form $\{x(t)\} = [U]\{g(t)\}$ with $g_i(t) = c_i \cos(\omega_i t - \phi_i)$ and $c_i \ge 0$ (handles rigid-body modes $\omega_1 = 0$ automatically).

* **Inputs:**
  * `U`: Any modal matrix (pass `umod` for $u_1 = 1$ exam form, or `phi` for mass-normalized modes).
  * `wv`: Natural frequencies list auto-saved by `modal_n`.
  * `q0`: Initial displacements vector, e.g., `{0.01, 0}`.
  * `dq0`: Initial velocities vector, e.g., `{0, 0}`.
  * `verb`: `0`/`false` (lean) or `1`/`true` (verbose).
* **Screen Output:**
  * **Lean (`0`):** Positive modal amplitudes `c` ($\{c_1, c_2, \dots\}$), phase angles `phi [rad]` ($\{\phi_1, \phi_2, \dots\} \in (-\pi, \pi]$), and final physical time responses `q1(t)`, `q2(t)`, ...
  * **Verbose (`1`):** Also prints `det(U)`, modal initial conditions `g(0)` and `dg(0)`, `phi [deg]`, uncoupled modal responses `g1(t)`, `g2(t)`, ..., and each mode's individual contribution (`m1`, `m2`, ...) to every coordinate.
* **Stored Variables:**
  * `cv`: List of non-negative modal amplitudes $c_i \ge 0$.
  * `phiv`: List of modal phase angles $\phi_i \in (-\pi, \pi]$ in radians.
  * `g0v`: List of initial modal displacements $g_i(0)$ from $[U]^{-1}\{q_0\}$.
  * `dg0v`: List of initial modal velocities $\dot{g}_i(0)$ from $[U]^{-1}\{\dot{q}_0\}$.
  * `gt`: Column vector of uncoupled modal time responses $g_i(t)$ in `t`.
  * `qt`: Column vector of physical time responses $q_j(t)$ in `t`.
  * `q1t`, `q2t`, `q3t`: Individual physical responses $q_1(t), q_2(t), q_3(t)$ in `t` (ready for Graphs).
  * `qmod`: $N\times N$ matrix where entry `qmod[j, i]` is mode $i$'s contribution $u_{j,i} g_i(t)$ to coordinate $j$.

---

### 2.4. `v.forcada(M, K, U, wv, F0, opt, verb)` — Forced Vibration Response
**Use when:** Forced vibration with force amplitude vector $\mathbf{F}_0$ (numerical or containing symbolic amplitudes like `{f, 0}` or `{f, m}`). Supports **both** `phi` and `umod` automatically by computing $\mathcal{M}_i = \{u\}_i^T [m] \{u\}_i$ and $\mathcal{K}_i = \{u\}_i^T [k] \{u\}_i$.

* **Inputs:**
  * `M`, `K`: Numerical mass and stiffness matrices.
  * `U`, `wv`: Modal matrix (`phi` or `umod`) and frequency list `wv` auto-saved by `modal_n` *(for `opt=2` only, you may pass `0, 0` if you skipped `modal_n`)*.
  * `F0`: Force amplitude vector, e.g., `{f, 0}`, `{f, m}`, or `{10, 0}`.
  * `opt`: Selects the analysis type (see table below).
  * `verb`: `0`/`false` (lean) or `1`/`true` (verbose).

| `opt` | Mode | Lean Output (`verb = 0`) | Extra in Verbose (`verb = 1`) |
| :---: | :--- | :--- | :--- |
| **`1`** | **Modal Basis**<br>$\mathbf{F}_0 g(t)$ | Full modal ODE per mode: `M1: dde + w1^2*eta = N1` (or `M1*dde + K1*eta = N1` for `umod`) | `F0`, `M_gen`, `K_gen`, `N0 = UT*F0` |
| **`2`** | **Harmonic FRF**<br>$\mathbf{F}_0\cos(\omega t)$ | Positive `Poles (w>0)`, rational phasors `Xj(w)`, static intercept `Xj(0)`, and positive interior antiresonances `Zeros (w>0)` | `Z(w)=K-w^2*M`, `det(Z(w))`, frequency breakpoints `brks (w)`, and phase intervals `psi (0/pi)` |
| **`3`** | **Step Force**<br>$\mathbf{F}_0 u(t)$ (zero ICs) | Modal responses `eta_i(t)`, per-mode physical terms `qj m1`, `qj m2`, and course upper bound `qj_max <=` $\sum_i |u_{j,i}\eta_i^{\max}|$ | `M_gen`, `K_gen`, `N0`, `eta_i_max`, combined `qj(t)`, and static displacement `qj_st` |
| **`4`** | **Periodic / Fourier**<br>*(run `fourier` first)* | Steady-state `qj(t)` + automatic resonance (`RESON!`) and rigid-body DC (`RIGID DC!`) alerts | `w0 [rad/s]`, `M_gen`, `N0`, modal `eta_i(t)` |
| **`0`** | **Help** | On-screen reminder of `opt` and `verb` values | — |

* **Stored Variables:**
  * **Shared (`opt = 1, 3, 4`):**
    * `mgen`: List of generalized modal masses $\mathcal{M}_i = \{u\}_i^T [m] \{u\}_i$.
    * `kgen`: List of generalized modal stiffnesses $\mathcal{K}_i = \{u\}_i^T [k] \{u\}_i$.
    * `n0v`: Column vector of generalized modal force amplitudes $\mathcal{N}_0 = [U]^T \mathbf{F}_0$.
  * **`opt = 2` (Harmonic FRF):**
    * `wpoles`: List of positive natural frequencies (poles) $\omega > 0$ from $\det(\mathbf{K}-\omega^2\mathbf{M}) = 0$.
    * `xw`: Column vector of rational response phasors $\overline{X}_j(\omega)$ in `w`.
    * `x0w`: Column vector of static responses $\overline{X}_j(0)$ (`0` if $\omega=0$ is a pole).
    * `x1w`, `x2w`, `x3w`: Individual response phasors $\overline{X}_1(\omega), \overline{X}_2(\omega), \overline{X}_3(\omega)$ in `w`.
  * **`opt = 3` (Step Force):**
    * `etad`: Column vector of modal step responses $\eta_i(t)$ in `t`.
    * `etamax`: Column vector of modal peak bounds $\eta_i^{\max} = 2\mathcal{N}_i/\mathcal{K}_i$ (`0` for unbounded rigid-body modes).
    * `qd`: Column vector of total physical step responses $q_j(t)$ in `t`.
    * `q1d`, `q2d`, `q3d`: Individual physical step responses $q_1(t), q_2(t), q_3(t)$ in `t`.
    * `qmod`: $N\times N$ matrix where `qmod[j, i]` is mode $i$'s step contribution to coordinate $j$.
    * `qstd`: Column vector of static displacements $q_{st,j}$.
    * `qmaxd`: Column vector of course upper bounds $\sum_i |u_{j,i}\eta_i^{\max}|$.
  * **`opt = 4` (Periodic / Fourier):**
    * `etap`: Column vector of modal periodic steady-state responses $\eta_i(t)$ in `t`.
    * `qp`: Column vector of physical periodic steady-state responses $q_j(t)$ in `t`.
    * `q1p`, `q2p`, `q3p`: Individual physical periodic responses $q_1(t), q_2(t), q_3(t)$ in `t`.

---

### 2.5. `v.fourier(fx, T, N, verb)` — Fourier Series Helper
**Use when:** Decomposing a periodic excitation $f(t)$ of period $T$ defined on $[0, T]$ into $N$ harmonics before calling `v.forcada(..., 4, verb)`. Follows the course form:
$$f(t) = \frac{A_0}{2} + \sum_{p=1}^{N}\left[A_p\cos(p\omega_0 t) + B_p\sin(p\omega_0 t)\right] = \frac{F_0}{2} + \sum_{p=1}^{N} F_p\cos(p\omega_0 t - \psi_p)$$

* **Inputs:**
  * `fx`: Expression in `t` over one period $[0, T]$ (e.g., `piecewise(10, t<0.25, -10)` or the 2D piecewise template).
  * `T`: Period in seconds.
  * `N`: Number of harmonics (e.g., `5`).
  * `verb`: `0`/`false` (lean) or `1`/`true` (verbose).
* **Screen Output:**
  * **Lean (`0`):** Fundamental frequency `w0 [rad/s]` ($\omega_0 = 2\pi/T$), `A0 (=F0)`, `A0/2 (DC)`, coefficient lists `Ap` and `Bp`, harmonic amplitudes `Fp (amp)`, and phase angles `psi_p [rad]`.
  * **Verbose (`1`):** Also prints harmonic frequencies `p*w0 [rad/s]`, `psi_p [deg]`, and the truncated series `f_N(t)`.
* **Stored Variables:**
  * `fw0`: Fundamental frequency $\omega_0 = 2\pi/T$ (rad/s).
  * `fwk`: List of harmonic frequencies $\{p\omega_0\}$ for $p = 1, \dots, N$ (rad/s).
  * `ff0`: Coefficient $A_0 = F_0 = \frac{2}{T}\int_0^T f(t)\,dt$.
  * `fa0`: Mean (DC) component $A_0/2 = F_0/2$ (consumed automatically by `forcada(..., 4)`).
  * `fan`: List of cosine coefficients $A_p$ for $p = 1, \dots, N$.
  * `fbn`: List of sine coefficients $B_p$ for $p = 1, \dots, N$.
  * `ffp`: List of combined harmonic amplitudes $F_p = \sqrt{A_p^2 + B_p^2} \ge 0$.
  * `fpsip`: List of 4-quadrant harmonic phase angles $\psi_p \in (-\pi, \pi]$ in radians.
  * `ft`: Truncated Fourier series $f_N(t)$ as an expression in `t`.

---

## 3. Common Exam Workflows

### A. Complete 2-DOF Problem (Symbolic $\rightarrow$ Numeric $\rightarrow$ Free $\rightarrow$ Forced)
```ti-basic
libShortcut("ndof","v")
DelVar m,k,r,f

© 1) Symbolic modes
ms:=[[4*m,m*r],[m*r,3/2*m*r^2]]
ks:=[[k,0],[0,5*k*r^2]]
v.modal_s(ms,ks,0)

© 2) Numeric modes (auto-saves wv, umod, phi)
mn:=ms|m=1 and r=0.5
kn:=ks|k=1000 and r=0.5
v.modal_n(mn,kn,0)

© 3) Free response in exam [U]*{g(t)} form (or pass phi)
v.livre(umod,wv,{0.01,0},{0,0},0)

© 4) Harmonic FRF, poles, static intercept & antiresonances
v.forcada(mn,kn,0,0,{f,0},2,0)

© 5) Modal equations & step response (works with phi or umod)
v.forcada(mn,kn,phi,wv,{f,m},1,0)
v.forcada(mn,kn,phi,wv,{f,0},3,0)
```

### B. Periodic Excitation via Fourier Series
Put the waveform amplitude inside `fx`, then pass a unit distribution vector (e.g., `{1, 0}`) as `F0`:
```ti-basic
DelVar t
v.fourier(piecewise(10,t<0.25,-10),0.5,5,0)
v.forcada(mn,kn,phi,wv,{1,0},4,0)
```

### C. Quick Verification on a Graphs Page
Insert a Graphs page (`Ctrl + I` $\rightarrow$ `2 Add Graphs`) in the same problem and enter:
* **Harmonic FRF magnitude:** `abs(x1w|w=x and f=1)`
* **Harmonic FRF phase ($0$ or $\pi$):** `when((x1w|w=x and f=1)>=0,0,pi)`
* **Free response in time:** `q1t|t=x`
* **Step response (total & per-mode):** `q1d|t=x and f=1`, `qmod[1,1]|t=x and f=1`, `qmod[1,2]|t=x and f=1`
* **Fourier input waveform:** `ft|t=x`
* **Fourier steady-state response:** `q1p|t=x`

---

## 4. Troubleshooting Checklist

* **`Error: Too many arguments` / old behavior after editing `ndof.tns`:** Make sure you pressed **`Ctrl + B`** on every edited tab, saved `ndof.tns` inside **`MyLib`**, and ran **`Tools > Refresh Libraries`** (or `Doc > 6 Refresh Libraries` on the handheld).
* **`Run fourier() first!`:** You called `forcada` with `opt=4` before running `v.fourier(...)` in the current document.
* **Unexpected numbers in symbolic expressions:** Run `DelVar m,k,r,f,t,w` to clear leftover values from earlier calculations.
* **Wrong phase angles in `livre` or `fourier`:** Verify `Doc > Settings > Document Settings > Angle` is set to **`Radian`**.