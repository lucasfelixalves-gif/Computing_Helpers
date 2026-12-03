# Mechanical Vibrations Calculator (1 GL) — User Guide

`vib_1gl.py` is an interactive Python calculator designed for the **TI-Nspire CX II** (MicroPython) and standard desktop Python environments. It automates routine calculations for **Single-Degree-of-Freedom (1 GL / SDOF)** mechanical vibration systems based on Chapters 3–6 of *Sistema com 1 GL*:

- **Module 1:** System Parameters & Blackboard Solver ($m, k, c, \omega_n, \xi, \omega_d, \delta$, characteristic roots)
- **Module 2 (Ch. 3):** Free Vibration Response & Logarithmic Decrement
- **Module 3 (Ch. 4):** Forced Harmonic Response, Transmissibility, Base Excitation, Rotating Unbalance, Vortex Shedding & FRFs
- **Module 4 (Ch. 5):** Periodic Excitation (Fourier Series Superposition)
- **Module 5 (Ch. 6):** Transient Response (Impulse, Step, Rectangular, Half-Sine Shock) & Central Finite Differences

---

## 1. Installation & Running

### On TI-Nspire CX II
1. Open **TI-Nspire CX Student Software** (or transfer the file via TI-Nspire CX Transfer Tool).
2. Insert a new **Python → New** page in a `.tns` document.
3. Paste the contents of `vib_1gl.py` into the editor.
4. Press **`Ctrl + R`** to run the script in the Python Shell.

### On a Computer (PC / Mac)
Run the script from your terminal:
```bash
python vib_1gl.py
```

---

## 2. General Controls & Conventions

- **Consistent Units (SI):** Use consistent SI units throughout ($m$ in $\text{kg}$, $k$ in $\text{N/m}$, $c$ in $\text{N}\cdot\text{s/m}$, $F$ in $\text{N}$, $t$ in $\text{s}$, $\omega$ in $\text{rad/s}$, $f$ in $\text{Hz}$).
- **Angular Systems:** For torsional/angular 1 GL systems ($J\ddot{\theta} + c_{eq}\dot{\theta} + k_{eq}\theta = M(t)$), enter the equivalent properties ($m_{eq} = J$, $k_{eq}$, $c_{eq}$) in Module 1. All outputs will correspond to angular quantities ($\theta, \dot{\theta}, \ddot{\theta}$, torque $M$).
- **Keeping Current Values:** Whenever a prompt shows a value in brackets, e.g., `Massa m / J [10]:`, press **`Enter`** without typing anything to keep the current value.
- **Clearing a Single Input:** In Module 1 edit menus, type **`c`** (or `clear`, `none`, `limpar`) to clear a specific input field so the solver can deduce it from other parameters.
- **Frequency Input Helper:** Whenever an excitation frequency is requested, you can choose between:
  1. $\omega$ ($\text{rad/s}$)
  2. $f$ ($\text{Hz}$)
  3. $N$ ($\text{rpm}$)
  4. $\beta = \omega / \omega_n$ (dimensionless frequency ratio — useful when $m$ and $k$ are not given)

---

## 3. Module-by-Module Guide

### Module 1: Parametros do Sistema (Blackboard Solver)
This module acts as the central memory for the rest of the calculator. You only need to enter the **known** parameters; the solver automatically deduces all remaining system properties.

**What you can enter:**
- **Option 1:** $m$ (or $J$), $k$ (or $k_t$), $c$
- **Option 2:** $\omega_n$, $f_n$, $T_n$
- **Option 3:** $\xi$ (as a decimal, e.g., `0.05` for $5\%$), $\omega_d$, $f_d$, $T_d$, $\delta$
- **Option 4:** Clear all system memory.

**What it automatically computes:**
- $c_c = 2\sqrt{mk} = 2m\omega_n$, $\xi = c/c_c$, $\omega_n = \sqrt{k/m}$, $f_n$, $T_n$
- $\omega_d = \omega_n\sqrt{1-\xi^2}$, $f_d$, $T_d$, $\delta = \frac{2\pi\xi}{\sqrt{1-\xi^2}}$
- System classification ($\xi = 0$, $0 < \xi < 1$, $\xi = 1$, $\xi > 1$)
- Characteristic equation roots $s_{1,2} = -\xi\omega_n \pm \omega_n\sqrt{\xi^2 - 1}$

> **Tip:** Because user inputs are stored separately from deduced values, changing $k$ or $\xi$ automatically recalculates everything cleanly without leaving stale values behind.

---

### Module 2: Regime Livre & Dec. Log. (Chapter 3)

#### 1. Resposta livre $x(t), v(t), a(t)$
Requires $\omega_n$ and $\xi$ in Module 1.
- Prompts for initial displacement $x_0$ and initial velocity $v_0 = \dot{x}_0$.
- Automatically selects the exact analytical form for the system's damping regime:
  - **Undamped ($\xi = 0$):** $A_1, A_2, A, \phi$
  - **Underdamped ($0 < \xi < 1$):** $A_1, A_2, A, \phi, \psi$, plus the **first zero-crossing** ($x(t)=0$) and **first peak/extremum** ($\dot{x}(t)=0$) for $t > 0$.
  - **Critically damped ($\xi = 1$):** $A_1, A_2'$, and extremum time (if $t > 0$).
  - **Overdamped ($\xi > 1$):** Both exponential ($C_1, C_2, s_1, s_2$) and hyperbolic ($A_1, A_2$) constants.
- Enters an interactive loop where you can evaluate $x(t)$, $\dot{x}(t)$, and $\ddot{x}(t)$ at any time $t$. Press `Enter` to exit.

#### 2. Decremento logaritmico
- **Option 1 (2 Peaks):** Enter $x(t_1)$, $x(t_1 + NT)$, and $N$ (number of periods). Computes $\delta$, exact $\xi$, approximate $\xi_{ap} = \delta/(2\pi)$, and the correction ratio $\xi/\xi_{ap}$. Optionally enter $T_d$ to get $\omega_d, \omega_n, f_d, f_n$, and save $\xi$ (and $T_d$) directly to Module 1.
- **Option 2 (Linear Regression):** Enter multiple consecutive peak amplitudes separated by spaces (corresponding to $N = 0, 1, 2, \dots$). Performs a least-squares fit on $\ln(x_N) = -\delta N + \ln(x_0)$ to filter measurement noise and compute $\delta$ and $\xi$.
- **Option 3 (Cycles to % Reduction):** Enter $\xi$ and a target reduction percentage (default `50%`). Computes the number of cycles $N$ required (and time if $T_d$ is known).

---

### Module 3: Regime Harmonico & FRF (Chapter 4)

#### 1. Excitacao Ativa (Forca e TR)
For $m\ddot{x} + c\dot{x} + kx = F\cos(\omega t)$.
- Computes $\mu$ (Dynamic Amplification Factor), phase lag $\phi$, static deflection $X_s = F/k$, steady-state amplitude $X(\omega)$, $V_{max} = \omega X$, $A_{max} = \omega^2 X$, and $B_1, B_2$.
- Computes **Force Transmissibility** $TR = F_T / F$, phase $\psi = \phi + \gamma$, transmitted force $F_T$, and whether the system is in the **isolation zone** ($\beta > \sqrt{2}$).
- Displays resonance peak info ($\beta_r, \omega_r, \mu_{max}, \mu(\beta=1)$) and undamped beating period $T_b$ (when $\xi = 0$).
- Optionally computes the **Total Response** $x(t) = x_h(t) + x_p(t)$ for given initial conditions $x_0, v_0$.

#### 2. Excitacao Passiva (Base Movel)
For base motion $y(t) = Y\cos(\omega t)$.
- Computes absolute displacement transmissibility $TR = X/Y$ and phase $\psi$.
- Computes relative displacement transmissibility $TR_r = Z/Y$ and phase $\phi$.
- Computes transmitted force ratio $F_T / (kY)$ and force $F_T$ (if $k$ and $Y$ are known).
- Displays the peak transmissibility $\beta_r$ and $TR_{max}$.

#### 3. Desequilibrio em Rotacao
For rotating unbalance $f(t) = m_0 e \omega^2 \sin(\omega t)$.
- Enter $m_0$ and $e$ (or directly the product $m_0 e$).
- Computes dimensionless amplitude $\frac{mX}{m_0 e}$, phase $\phi$, centrifugal force $F_{eq} = m_0 e \omega^2$, transmitted force $F_T$, amplitude $X(\omega)$, and peak resonance ratio $\beta_p = 1/\sqrt{1-2\xi^2}$.

#### 4. Vortices (Escoamentos)
For Karman vortex shedding on cylindrical structures.
- Computes shedding frequency $f = S \frac{v \sin\theta}{d}$ (default $S = 0.2, \theta = 90^\circ$), frequency ratio $\beta = f/f_n$, and critical flow velocity $v_{cr}$ for resonance ($f = f_n$).
- Optionally computes Reynolds number $Re$ and harmonic drag force amplitude $F_0 = \frac{1}{2} C \rho v^2 A$.

#### 5. FRF (Receptancia / Mobilidade / Acelerancia)
Requires $m, k, c$ in Module 1 and an excitation frequency $\omega$.
- Computes Real part, Imaginary part, Magnitude, and Phase for:
  - **Receptance** $\alpha(j\omega) = \frac{1}{(k - \omega^2 m) + j\omega c}$
  - **Mobility** $Y(j\omega) = j\omega \alpha(j\omega)$ (plus Nyquist circle center and radius $\frac{1}{2c}$)
  - **Accelerance** $A(j\omega) = -\omega^2 \alpha(j\omega)$

---

### Module 4: Regime Periodico / Fourier (Chapter 5)
Computes steady-state response to a periodic force $f(t) = \frac{F_0}{2} + \sum F_p \cos(p\omega t - \psi_p)$ by harmonic superposition.
- **Mode 1 (Custom Harmonics):** Enter $F_0$, the number of harmonics, and each harmonic's $(p, F_p, \psi_p)$.
- **Mode 2 (Square Wave Preset):** Built-in expansion for the $\pm F$ even square wave from Chapter 5 up to $p_{max}$.
- Outputs a table of $p$, $\beta_p = p\beta$, $\mu_p$, $X_p$, and $\phi_p$, plus the upper bound $x_{max} \le \frac{F_0}{2k} + \sum |X_p|$.
- Allows evaluating the total periodic displacement $x(t)$ at any time $t$.

---

### Module 5: Regime Transiente & DFC (Chapter 6)

#### 1. Impulso ($h(t)$ e $x(t)$)
Requires $m, \omega_n, \xi$ in Module 1.
- Enter impulse $\tilde{F}$ ($\text{N}\cdot\text{s}$) and application time $\tau$.
- Displays equivalent initial velocity $v_0 = \tilde{F}/m$, first peak time/amplitude (if underdamped), and evaluates $h(t-\tau)$ and $x(t)$ at any $t$.

#### 2. Degrau / Pulso Rectangular
Requires $k, \omega_n, \xi$ in Module 1.
- Enter force $F_0$ and duration $t_c$ (enter `0` for an infinite step).
- Displays $X_s = F_0/k$, the undamped shock spectrum maximum $x_{max}/X_s$ (and whether it occurs in Phase I or Phase II), and evaluates the exact damped/undamped response $x(t)$ at any $t$.

#### 3. Choque Meia Onda Seno ($\xi = 0$)
- Enter pulse duration $t_c$ and natural period $T_n$ (plus optional $F_0$).
- Computes $t_c/T_n$, maximum response in Phase I and Phase II, global $x_{max}/X_s$, and evaluates $x(t)$ at any $t$.

#### 4. Diferencas Finitas Centradas (Numerical Integration)
Requires $m, k, c$ in Module 1.
- Displays the stability limit $\Delta t_{cr} = T_n / \pi = 2/\omega_n$ and recommended step $T_n/10$.
- Supports 5 force types: Free ($f=0$), Step/Rectangular, $F\cos(\omega t)$, $F\sin(\omega t)$, or manually entered discrete values $f_0, f_1, \dots$.
- Prints all **preliminary constants** ($a_0, a_1, a_2, a_3, \ddot{x}_0, x_{-\Delta t}, \bar{m}, k-a_2m, a_0m-a_1c$) for easy verification of hand calculations.
- Prints a paginated step-by-step table of $t_i, f_i, \bar{f}_i, x_{i+1}, x_i, v_i, a_i$ and the maximum $|x|$ reached.

---

## 4. Quick Troubleshooting

- **"`[!] Defina m, k e c no Modulo 1`":** The selected sub-module needs physical parameters (not just $\xi$ and $\beta$). Go to Module 1 and enter the missing values.
- **Over-constrained inputs in Module 1:** If you enter conflicting values (e.g., $m, k$, and a different $\omega_n$), clear the unwanted input by typing `c` in Module 1 so the solver can deduce it consistently.
- **Screen scrolling on TI-Nspire:** Output is paginated with `[Enter para voltar...]` or `[Enter p/ mais passos...]`. Press **`Enter`** to continue.