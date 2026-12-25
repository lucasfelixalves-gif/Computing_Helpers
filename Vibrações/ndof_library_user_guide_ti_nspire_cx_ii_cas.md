# `ndof` Library — Quick User Guide (TI-Nspire CX II CAS)

A practical reference for using the `ndof.tns` library to solve undamped $N$-DOF mechanical vibration problems quickly and cleanly on the TI-Nspire CX II CAS.

---

## 1. Quick Setup (Every New Problem)

1. **Create a short alias** on your Calculator page so you do not have to type `ndof\` every time:
   ```ti-basic
   libShortcut("ndof","v")
   ```
2. **Optimize the visor display:** Go to `Doc > Settings > Document Settings > Display Digits` and select **`Float 4`** or **`Float 5`**. This keeps screen outputs compact without losing internal precision.
3. **Clear symbolic variables** before entering symbolic matrices or force amplitudes:
   ```ti-basic
   DelVar m,k,r,f,t,w
   ```
4. **Vector input flexibility:** Anywhere a vector is required (`q0`, `dq0`, `f0`), you can enter a simple list `{a, b}`, a row matrix, or a column matrix.
5. **The `verb` (Verbose) flag:** Every function ends with `verb`:
   * **`0` or `false` (Lean):** Prints only essential final results—ideal for the small calculator visor.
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
**Use when:** You have numerical `M` and `K`. **Run this first** before `livre` or `forcada` (options 1, 3, and 4), as it automatically saves `wv` and `phi`.

* **Inputs:**
  * `M`, `K`: Numerical $N\times N$ symmetric matrices.
  * `verb`: `0`/`false` (lean) or `1`/`true` (verbose).
* **Screen Output:**
  * **Lean (`0`):**
    * `w [rad/s]`: Natural frequencies $\{\omega_1, \omega_2, \dots\}$ sorted lowest to highest.
    * `Modes (cols, u1=1)`: Mode shape matrix (**Column $i$ = Mode $i$**), scaled so the top entry is $1$ (easiest for sketching mode shapes and locating nodes).
    * `Phi (cols, M-norm)`: Mass-normalized modal matrix $\boldsymbol{\Phi}$ (**Column $i$ = $\boldsymbol{\phi}_i$**), satisfying $\boldsymbol{\Phi}^T\mathbf{M}\boldsymbol{\Phi} = \mathbf{I}$.
    * `Check PhiT*M*Phi=I: OK`: Confirms orthogonality and valid symmetric matrices.
  * **Verbose (`1`):** Also prints `M^-1*K`, `w^2`, `f [Hz]`, modal masses for the $u_1=1$ modes, and the full $\boldsymbol{\Phi}^T\mathbf{M}\boldsymbol{\Phi}$ and $\boldsymbol{\Phi}^T\mathbf{K}\boldsymbol{\Phi}$ matrices.
* **Stored Variables:**
  * `wv`: List of $\omega_i$ (rad/s).
  * `w2v`: List of $\omega_i^2$.
  * `phi`: Mass-normalized modal matrix $\boldsymbol{\Phi}$.
  * `umod`: Mode shape matrix normalized by $u_1 = 1$.

---

### 2.3. `v.livre(M, phi, wv, q0, dq0, verb)` — Free Vibration Response
**Use when:** Undamped free vibration from initial displacements and velocities (handles rigid-body modes $\omega_1 = 0$ automatically).

* **Inputs:**
  * `M`: Numerical mass matrix.
  * `phi`, `wv`: Auto-saved by `modal_n`.
  * `q0`: Initial displacements, e.g., `{0.01, 0}`.
  * `dq0`: Initial velocities, e.g., `{0, 0}`.
  * `verb`: `0`/`false` (lean) or `1`/`true` (verbose).
* **Screen Output:**
  * **Lean (`0`):** Final physical time responses `q1(t)`, `q2(t)`, ...
  * **Verbose (`1`):** Also prints modal initial conditions `eta(0)` and `d_eta(0)`, uncoupled modal responses `eta1(t)`, `eta2(t)`, ..., and each mode's individual contribution (`m1`, `m2`, ...) to every coordinate.
* **Stored Variables:**
  * `q1t`, `q2t`, `q3t`: Physical responses as expressions in `t`.
  * `qt`, `etat`, `eta0v`, `deta0v`, `qmod` (matrix where entry $[j,i]$ is mode $i$'s contribution to coordinate $j$).

---

### 2.4. `v.forcada(M, K, phi, wv, F0, opt, verb)` — Forced Vibration Response
**Use when:** Forced vibration with force amplitude vector $\mathbf{F}_0$ (numerical or containing a symbolic amplitude like `{f, 0}`).

* **Inputs:**
  * `M`, `K`: Numerical mass and stiffness matrices.
  * `phi`, `wv`: Auto-saved by `modal_n` *(for `opt=2` only, you may pass `0, 0` if you skipped `modal_n`)*.
  * `F0`: Force amplitude vector, e.g., `{f, 0}` or `{10, 0}`.
  * `opt`: Selects the analysis type (see table below).
  * `verb`: `0`/`false` (lean) or `1`/`true` (verbose).

| `opt` | Mode | Lean Output (`verb = 0`) | Extra in Verbose (`verb = 1`) | Stored Variables |
| :---: | :--- | :--- | :--- | :--- |
| **`1`** | **Modal Basis**<br>$\mathbf{F}_0 g(t)$ | `dd_eta+w^2*eta = N0*g(t)`<br>`Mi {w^2, N0}` for each mode $i$ | `F0`, `N0 = PhiT*F0` | `n0v` |
| **`2`** | **Harmonic FRF**<br>$\mathbf{F}_0\cos(\omega t)$ | Rational phasors `X1(w)`, `X2(w)`, ... and antiresonance zeros `Zeros Xj (w)` | `Z(w)=K-w^2*M`, `det(Z(w))` | `xw`, `x1w`, `x2w`, `x3w` |
| **`3`** | **Step Force**<br>$\mathbf{F}_0 u(t)$ (zero ICs) | `q1(t)`, `q2(t)`, ... and `{st, max}` (static displacement & peak upper bound) | `N0`, `eta_i(t)`, and per-mode parts `m1`, `m2` | `qd`, `etad`, `qmod`, `q1d`, `q2d`, `q3d` |
| **`4`** | **Periodic / Fourier**<br>*(run `fourier` first)* | Steady-state `q1(t)`, `q2(t)`, ... + automatic resonance alerts (`RESON!`) | `w0`, `N0`, modal `eta_i(t)` | `qp`, `etap`, `q1p`, `q2p`, `q3p` |
| **`0`** | **Help** | On-screen reminder of `opt` and `verb` values | — | — |

---

### 2.5. `v.fourier(fx, T, N, verb)` — Fourier Series Helper
**Use when:** Decomposing a periodic excitation $f(t)$ of period $T$ into $N$ harmonics before calling `v.forcada(..., 4, verb)`. Works with continuous or `piecewise(...)` functions of `t`.

* **Inputs:**
  * `fx`: Expression in `t` over one period $[0, T]$ (e.g., `piecewise(10, t<0.25, -10)` or the 2D piecewise template).
  * `T`: Period in seconds.
  * `N`: Number of harmonics (e.g., `5`).
  * `verb`: `0`/`false` (lean) or `1`/`true` (verbose).
* **Screen Output:**
  * **Lean (`0`):** Fundamental frequency `w0 [rad/s]` ($\Omega = 2\pi/T$), `DC (a0/2)`, and coefficient lists `ak` and `bk`.
  * **Verbose (`1`):** Also prints `a0`, combined harmonic amplitudes `Ck` ($\sqrt{a_k^2+b_k^2}$), and the truncated series `f_N(t)`.
* **Stored Variables:** `fw0` ($\Omega$), `fa0` ($a_0/2$), `fan` ($a_k$ list), `fbn` ($b_k$ list), and `ft` (truncated series in `t`).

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

© 2) Numeric modes (auto-saves wv and phi)
mn:=ms|m=1 and r=0.5
kn:=ks|k=1000 and r=0.5
v.modal_n(mn,kn,0)

© 3) Free response from initial conditions
v.livre(mn,phi,wv,{0.01,0},{0,0},0)

© 4) Harmonic FRF & antiresonances
v.forcada(mn,kn,phi,wv,{f,0},2,0)

© 5) Modal equations & step response
v.forcada(mn,kn,phi,wv,{f,0},1,0)
v.forcada(mn,kn,phi,wv,{f,0},3,1)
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
* **Free response in time:** `q1t|t=x`
* **Step response in time:** `q1d|t=x and f=1`
* **Fourier input waveform:** `ft|t=x`
* **Fourier steady-state response:** `q1p|t=x`

---

## 4. Troubleshooting Checklist

* **`Error: Too many arguments` / old behavior after editing `ndof.tns`:** Make sure you pressed **`Ctrl + B`** on every edited tab, saved `ndof.tns` inside **`MyLib`**, and ran **`Tools > Refresh Libraries`** (or `Doc > 6 Refresh Libraries` on the handheld).
* **`Run fourier() first!`:** You called `forcada` with `opt=4` before running `v.fourier(...)` in the current document.
* **Unexpected numbers in symbolic expressions:** Run `DelVar m,k,r,f,t,w` to clear leftover values from earlier calculations.