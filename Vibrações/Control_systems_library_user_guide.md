# TI-Nspire CX II CAS — Control Systems Library (`ctrl.tns`) User Guide

A quick-reference manual for using the `ctrl.tns` library during **Control Systems (M.EM004)** exercises and exams.

---

## 1. Quick Setup (Do This Once per Document)

At the start of a new Calculator document (in **Problem 1**):

1. **Refresh libraries** (if you just edited `CtrlSys.tns`): press **`doc > 6: Refresh Libraries`**.
2. **Create a 1-letter shortcut** so you don't have to type `ctrl\` every time:
   ```text
   libShortcut("CtrlSys", "c")
   ```
3. **Clear symbolic variables** so they don't hold leftover numbers:
   ```text
   DelVar s, w, x, t
   ```
4. **Recommended Settings:** `doc > 7: Settings & Status > 2: Document Settings` $\rightarrow$ **Display Digits: `Float 4` or `Float 5`**. (Angle mode can be **RAD** or **DEG**—all routines handle both automatically.)

> **Note:** On the handheld, the shortcut separator is a backslash (`c.specs(...)`). In some TI-Nspire display modes it renders as a dot (`c.specs(...)`).

---

## 2. Exam Quick-Reference Cheat Sheet

| What the Exam Asks | Command to Run |
| :--- | :--- |
| Convert $M_p\%$, $t_s$, $f_b$ into $\zeta$, $\omega_n$, $\phi_m$ | `c.specs(Mp%, ts2, fbHz, 1, 0)` |
| Convert $\zeta$, $\omega_n$ into $M_p\%$, $t_s$, $f_b$, $\phi_m$ | `c.specs(z, wn, 0, 2, 0)` |
| Verify final $M_p\%$, $t_s$, $f_b$, $e_{ss}$, poles of your controller | `c.cl_an(Gc, Gp, 1, 1)` |
| Get Bode corners, slopes, phase breakpoints, PM & GM | `c.bode_m(Gol, 0, 1)` |
| Size a Lead, Lag, or frequency-domain PI compensator | `c.comp_f(p1, p2, wc, opt, 1)` |
| Compute Ziegler-Nichols 1st or 2nd method PID gains | `c.zn(p1, p2, K, opt, 1)` |
| Discretize PID / PI-D / I-PD or find max $T_s$ from $f_{\max}$ | `c.disc(Kp, Ti, Td, Ts, opt, 1)` |

### Universal Conventions
* **`verb` (always the last argument):**
  * `0` = **Lean mode** (only the headline answers you need immediately).
  * `1` = **Verbose mode** (prints intermediate steps, extra metrics, and plotting reminders).
* **`opt = 0` (built-in help):** If you forget what `opt` or the arguments mean in `specs`, `comp_f`, `zn`, or `disc`, pass `0` for `opt` (e.g., `c.comp_f(0,0,0,0,0)`) to print a one-line reminder on screen.

---

## 3. Function-by-Function Reference

### 3.1. `c.specs(aa1, aa2, aa3, opt, verb)`
Translates between time/frequency specifications and 2nd-order parameters. **No transfer function is needed.**

#### Inputs
| Mode (`opt`) | `aa1` | `aa2` | `aa3` |
| :--- | :--- | :--- | :--- |
| **`1` (Forward: Specs $\rightarrow$ Targets)** | Max overshoot $M_p$ in `\%` (pass `0` if not given) | Max settling time $t_{s,2\%}$ in `s` (pass `0` if not given) | Min bandwidth $f_b$ in `Hz` (pass `0` if not given) |
| **`2` (Reverse: Params $\rightarrow$ Metrics)** | Damping ratio $\zeta$ | Natural frequency $\omega_n$ in `rad/s` | `0` (unused) |

#### Outputs
* **Lean (`verb=0`):**
  * `opt=1`: `z min` ($\zeta$), `wn(ts2)` ($\omega_n$ from $t_s$), `wn(fb)` ($\omega_n$ from $f_b$), `wn bind` (the larger/binding $\omega_n$), `PM [deg]` (target phase margin $\phi_m$).
  * `opt=2`: `Mp [%]`, `ts(2%)`, `fb [Hz]`, `PM [deg]`.
* **Verbose (`verb=1`):** Also prints `wb/wn`, `wc [rad/s]`, `wb [rad/s]`, `fb [Hz]`, `sigma` ($\zeta\omega_n$), `wd` ($\omega_d$), `Mr` and `Mr [dB]` (resonant peak), `ts(5%)`, and `tp [s]`.
* **Stored Globals:** `z0`, `wn0`, `pm0`, `wc0`, `wb0`, `fb0`.

#### Example (Astronaut Exam Q1c: $M_p < 1\%$, $t_{s,2\%} < 200\text{ ms}$, $f_b > 4\text{ Hz}$)
```text
c.specs(1, 0.2, 4, 1, 0)
```
Output: `z min = 0.8261`, `wn(ts2) = 24.21`, `wn(fb) = 30.05`, `wn bind = 30.05`, `PM [deg] = 70.90`.

---

### 3.2. `c.cl_an(ggc, ggp, hh, verb)`
Analyzes a closed-loop system and verifies the **actual** achieved performance (including exact numerical $-3\text{ dB}$ bandwidth and exact overshoot when a PI zero is present).

#### Inputs
* **`ggc`:** Controller transfer function in `s` (e.g., `150*(1+1/(0.05*s))` or a stored global like `gc0`).
* **`ggp`:** Plant transfer function in `s` (e.g., `0.2/s`).
* **`hh`:** Feedback path transfer function:
  * `1` = Standard **unity feedback** (P, PI, PID, Lead, Lag).
  * `1 + Ti*s` (or any $H(s)$) = **Non-unity feedback** (e.g., I-P or P-D structures).
  * `0` = **Direct closed-loop mode** (pass `ggc = 1` and put your already-known $G_{CL}(s)$ in `ggp`).
* **`verb`:** `0` (lean) or `1` (verbose).

#### Outputs
* **Lean (`verb=0`):**
  * `CLTF`: Simplified closed-loop transfer function $G_{CL}(s)$.
  * `Poles`: All closed-loop poles (warns if unstable/marginal).
  * `Zeros (NOTE!)`: Shown if finite closed-loop zeros exist (e.g., from a PI controller).
  * `Type`, `Kdc` (DC gain), `ess(step)` (steady-state step error), and `Kv` (velocity constant if $e_{ss}=0$).
  * `2nd z, wn`, `2nd Mp%, ts2`, `2nd fb [Hz]`: Standard 2nd-order estimates from the dominant poles.
  * `Exact wb [rad/s]`, `Exact fb [Hz]`: **Exact** numerical $-3\text{ dB}$ closed-loop bandwidth.
  * `Exact Mp% (zero)`, `Exact tp [s]`: Automatically computed whenever a finite closed-loop zero exists, giving the true overshoot instead of the 2nd-order approximation.
* **Verbose (`verb=1`):** Also prints `OLTF`, `CharPoly` (characteristic polynomial), `2nd ts5, tp`, `PFE` (partial fraction expansion of $G_{CL}(s)/s$), `y(t)` (exact time-domain step response), and the Graphs plotting reminder.
* **Stored Globals:** `gol`, `gcl`, `clp`, `clz`, `pfe`, `yt`, `yx` (for Graphs), `cldbw`, `cldbx` (for Graphs).

#### Example
```text
c.cl_an(150*(1+1/(0.1*s)), 0.2/s, 1, 1)
```

---

### 3.3. `c.bode_m(ggol, ww0, verb)`
Breaks down any open-loop transfer function into Bode factors, computes exact stability margins, and prepares semi-log plotting variables.

#### Inputs
* **`ggol`:** Open-loop transfer function in `s` in **any form** (expanded, factored, `Gc*Gp`, or the stored global `gol`). You do **not** need to put it in standard Bode form first.
* **`ww0`:** Specific frequency $\omega_0\text{ [rad/s]}$ at which to evaluate exact $|G(j\omega_0)|_{\text{dB}}$ and $\angle G(j\omega_0)$. Pass `0` if not needed.
* **`verb`:** `0` (lean) or `1` (verbose).

#### Outputs
* **Lean (`verb=0`):**
  * `Type N`: Number of integrators ($1/s^N$).
  * `K, K[dB]`: Standard Bode gain $K$ and $20\log_{10}|K|$.
  * `Init slp, ph`: Initial low-frequency slope ($-20N\text{ dB/dec}$) and phase ($-90N^\circ$, minus $180^\circ$ if $K<0$).
  * Factor list: Every real zero/pole (`Z real wc, mlt` / `P real wc, mlt`) and complex pair (`Z cpx wn, z` / `P cpx wn, z`).
  * `wgc [rad/s]`, `PM [deg]`: Exact gain crossover frequency and Phase Margin.
  * `wpc [rad/s]`, `GM [dB]`: Exact phase crossover frequency and Gain Margin (`inf` if none).
  * `At w0: dB, deg`: Exact magnitude and phase at `ww0` (only shown if `ww0 > 0`).
* **Verbose (`verb=1`):** Under each factor, prints `dSlp, ph pts` = `{slope change [dB/dec], 0.1*wc, wc, 10*wc}` so you can sketch the asymptotic Bode plot on paper directly from the screen.
* **Stored Globals:** `gdbw`, `phw` (linear $\omega$), `gdbx`, `phx` (semi-log $x = \log_{10}\omega$ for Graphs).

#### Example
```text
c.bode_m(40/(s*(s+1)*(s+4)), 0, 1)
```

---

### 3.4. `c.comp_f(pp1, pp2, wwc, opt, verb)`
Sizes frequency-domain compensators and stores the resulting transfer function in `gc0`.

#### Inputs
| `opt` | Compensator | `pp1` | `pp2` | `wwc` |
| :--- | :--- | :--- | :--- | :--- |
| **`1`** | **Phase-Lead** $K\frac{1+T_1 s}{1+T_2 s}$ | Desired phase boost $\phi_{\max}$ `[deg]` | DC gain $K$ | Target $\omega_m$ `[rad/s]` (pass `0` first to get $L_m$!) |
| **`2`** | **Phase-Lag** $K\frac{1+T_2 s}{1+T_1 s}$ | Required attenuation `[dB]` (positive number) | DC gain $K$ | Desired new $\omega_c$ `[rad/s]` |
| **`3`** | **PI (Freq.)** $K_p\left(1+\frac{1}{T_i s}\right)$ | Proportional gain $K_p$ | Decade factor $k$ (e.g., `10` for $\omega_z = \omega_c/10$) | Target $\omega_c$ `[rad/s]` |

#### Outputs & Stored Globals
* **Lead (`opt=1`):** Prints `alpha`, `Lm [dB]` (magnitude boost at $\omega_m$), `T1(z), T2(p)`, and `Gc(s)`. Verbose adds `sin(phm)` and `wz, wp`. Stores `al0`, `t10`, `t20`, `gc0`.
* **Lag (`opt=2`):** Prints `beta`, `T2(z), T1(p)`, and `Gc(s)`. Verbose adds `wz, wp` and exact `Lag at wc [deg]`. Stores `bt0`, `t10`, `t20`, `gc0`.
* **PI (`opt=3`):** Prints `Ti`, `wz = 1/Ti`, and `Gc(s)`. Verbose adds `Lag at wc [deg]` and `Boost at wc [dB]`. Stores `ti0`, `gc0`.

#### Example (2-Step Lead Design)
1. Find $\alpha$ and $L_m$ first (pass `wwc = 0`):
   ```text
   c.comp_f(44, 1.26, 0, 1, 0)
   ```
   $\rightarrow$ `alpha = 0.1802`, `Lm [dB] = 7.443`.
2. Find the frequency $\omega_m$ where $|K G(j\omega_m)|_{\text{dB}} = -7.443\text{ dB}$ (say $\omega_m = 4.5\text{ rad/s}$), then re-run:
   ```text
   c.comp_f(44, 1.26, 4.5, 1, 1)
   ```
3. Immediately verify the compensated system:
   ```text
   c.bode_m(gc0*gp, 0, 0)
   ```

---

### 3.5. `c.zn(pp1, pp2, kkk, opt, verb)`
Computes P, PI, and PID parameters using the **1st or 2nd Ziegler-Nichols method**.

#### Inputs
| `opt` | Method | `pp1` | `pp2` | `kkk` |
| :--- | :--- | :--- | :--- | :--- |
| **`1`** | **1st Method (Open-Loop Step)** | Delay $L$ `[s]` | Time constant $T$ `[s]` | Plant static gain $K = \Delta y/\Delta u$ (pass `1` if already normalized) |
| **`2`** | **2nd Method (Closed-Loop Oscillation)** | Ultimate gain $K_u$ *(include minus sign if plant has negative gain!)* | Ultimate period $P_u$ `[s]` | `0` (unused) |

#### Outputs & Stored Globals
* **Lean (`verb=0`):** Prints `P: Kp`, `PI: Kp, Ti`, and `PID: Kp, Ti, Td`.
* **Verbose (`verb=1`):** Also prints `a = K*L/T` (for `opt=1`) and the ready-to-write transfer functions `PI Gc` and `PID Gc`.
* **Stored Globals:** `gcp`, `gcpi`, `gcpid`.

#### Examples
* **1st Method (Appeal Exam Q2c: $L=25$, $T=180$, $\Delta y/\Delta u = 100/1 = 100$):**
  ```text
  c.zn(25, 180, 100, 1, 1)
  ```
* **2nd Method (Normal Exam Q2d: negative-gain cooling valve, $K_u = -3$, $P_u = 16\text{ s}$):**
  ```text
  c.zn(-3, 16, 0, 2, 1)
  ```

---

### 3.6. `c.disc(kkp, tti, ttd, tts, opt, verb)`
Generates backward-finite-difference digital PID equations (symbolic or numeric) and computes ZOH sampling period bounds.

#### Inputs
| `opt` | Mode | `kkp` | `tti` | `ttd` | `tts` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`1`** | **Standard PID** (on error $e$) | $K_p$ | $T_i$ (or `0` for PD) | $T_d$ (or `0` for PI) | $T_s$ |
| **`2`** | **PI-D** (derivative on $y$ only) | $K_p$ | $T_i$ | $T_d$ | $T_s$ |
| **`3`** | **I-PD** (P and D on $y$ only) | $K_p$ | $T_i$ | $T_d$ | $T_s$ |
| **`4`** | **ZOH Sampling Period** ($f_N \ge 10 f_{\max}$) | $f_{\max}$ `[Hz]` | `0` | `0` | `0` |

#### Outputs & Stored Globals
* **`opt=1..3`:** Prints the difference equation structure and each grouped coefficient (`b0, b1, b2` or `cr0, cr1, cy0, cy1, cy2`). Verbose prints the full combined expression `uk`. Stores `uk`.
* **`opt=4`:** Prints `fs min [Hz]`, `Ts max [s]`, and `Ts max [ms]`. Verbose adds `fN >= 10*fmax`, `ws [rad/s]`, and the ZOH phase lag at $f_{\max}$ (`-9 deg`).

#### Examples (Normal Exam Q3b & Q3c)
* **Symbolic PI-D difference equation:**
  ```text
  c.disc(kp, ti, td, ts, 2, 1)
  ```
* **Max sampling period for $f_{\max} = 100\text{ Hz}$:**
  ```text
  c.disc(100, 0, 0, 0, 4, 1)
  ```

---

## 4. How to Plot on the TI-Nspire (Step Response & Bode)

Never plot inside TI-Basic. Instead, run `cl_an` or `bode_m` on your **Calculator** page, then insert a **Graphs** page in the **same Problem** (`Ctrl + I > 2: Add Graphs`).

### 4.1. Plotting the Exact Step Response (after `c.cl_an`)
1. On the Graphs page, type:
   ```text
   f1(x) = yx
   ```
   *(Here `x` is time $t$ in seconds, already adjusted for your calculator's RAD/DEG setting.)*
2. Adjust the window (`menu > 4: Window/Zoom > 1: Window Settings`):
   * `XMin = 0`, `XMax = 2 * ts2` (e.g., `0.4` for a `0.2 s` settling time)
   * `YMin = 0`, `YMax = 1.4` (for a unit-step response)
3. Use `menu > 6: Analyze Graph > 3: Maximum` to visually confirm peak overshoot and peak time.

### 4.2. Plotting the Exact Semi-Log Bode Diagram (after `c.bode_m`)
`bode_m` pre-converts $\omega$ to a logarithmic axis using $\omega = 10^x$, so **$x$ is the exponent of 10**:

| Graph $x$-axis value | $-2$ | $-1$ | $0$ | $1$ | $2$ | $3$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Actual $\omega$ `[rad/s]`** | $0.01$ | $0.1$ | $1$ | $10$ | $100$ | $1000$ |

1. **Magnitude plot (dB):**
   ```text
   f1(x) = gdbx
   ```
   *Suggested window:* `XMin = -1`, `XMax = 3`, `YMin = -60`, `YMax = 40`.
2. **Phase plot (degrees, continuous/unwrapped):**
   ```text
   f2(x) = phx
   ```
   *Suggested window:* `XMin = -1`, `XMax = 3`, `YMin = -270`, `YMax = 0`.
3. **Closed-loop magnitude (after `c.cl_an`):**
   ```text
   f1(x) = cldbx
   ```
   *Tip:* Add `f2(x) = -3` (for unity DC gain) and find the intersection to see the $-3\text{ dB}$ bandwidth visually.

---

## 5. End-to-End Exam Workflows

### Workflow A: Analytical Controller Design (Exam Q1c & Q1d)
1. **Translate specs:** `c.specs(1, 0.2, 4, 1, 0)` $\rightarrow$ get required $\zeta$ and binding $\omega_n$.
2. **Solve for controller gains** ($K_p, T_i$ or $K_d$) on paper (or with `solve(...)`) using `z0` and `wn0`.
3. **Verify final metrics:** `c.cl_an(Gc, Gp, 1, 1)` $\rightarrow$ read off exact `fb`, `Mp%`, `ts2`, and `ess`.
4. **Sanity-check plot:** On Graphs page, plot `f1(x) = yx`.

### Workflow B: Frequency-Domain Compensation (Exam Q3)
1. **Inspect uncompensated plant:** `c.bode_m(Gp, 0, 1)` $\rightarrow$ get corners, current $\omega_c$, and PM.
2. **Size compensator:** `c.comp_f(ph_need, K, wm, 1, 1)` $\rightarrow$ stores controller in `gc0`.
3. **Verify compensated Bode:** `c.bode_m(gc0*Gp, 0, 0)` $\rightarrow$ confirm new PM and GM.
4. **Verify closed-loop response:** `c.cl_an(gc0, Gp, 1, 0)` $\rightarrow$ confirm final $M_p\%$, $t_s$, and $f_b$.
