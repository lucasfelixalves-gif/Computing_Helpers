import math

EPS = 1e-9
PI = math.pi
TWO_PI = 2.0 * PI

# ==========================================
# FUNCOES AUXILIARES GLOBAIS
# ==========================================
def fmt(val, casas=4):
    if val is None:
        return "---"
    if abs(val) < 1e-12:
        val = 0.0
    return ("{0:." + str(casas) + "g}").format(val)

def ler_input(texto, var_atual, limpar=False):
    disp = "Vazio" if var_atual is None else fmt(var_atual)
    inp = input(texto.format(disp)).strip()
    if not inp:
        return var_atual
    if limpar and inp.lower() in ('c', 'clear', 'none', 'limpar'):
        return None
    try:
        return float(inp)
    except ValueError:
        print("Valor invalido. Mantido.")
        return var_atual

def aguardar(msg="\n[Enter para voltar...]"):
    input(msg)

def ler_freq_exc(wn):
    print("Entrada de frequencia:")
    print("1. w (rad/s) | 2. f (Hz)")
    print("3. N (rpm)   | 4. beta (w/wn)")
    op = input("Tipo [1]: ").strip()
    if op == '2':
        f = ler_input("Frequencia f (Hz) [{0}]: ", None)
        if f is None:
            return None, None
        w = TWO_PI * f
        b = (w / wn) if (wn is not None and wn > EPS) else None
        return w, b
    elif op == '3':
        n_rpm = ler_input("Rotacao N (rpm) [{0}]: ", None)
        if n_rpm is None:
            return None, None
        w = TWO_PI * n_rpm / 60.0
        b = (w / wn) if (wn is not None and wn > EPS) else None
        return w, b
    elif op == '4':
        b = ler_input("Razao beta = w/wn [{0}]: ", None)
        if b is None:
            return None, None
        w = (b * wn) if wn is not None else None
        return w, b
    else:
        w = ler_input("Freq. angular w (rad/s) [{0}]: ", None)
        if w is None:
            return None, None
        b = (w / wn) if (wn is not None and wn > EPS) else None
        return w, b

# ==========================================
# ESTADO GLOBAL E SOLVER (QUADRO NEGRO)
# ==========================================
CHAVES_SIS = ['m', 'k', 'c', 'wn', 'fn', 'Tn', 'cc', 'xi', 'wd', 'fd', 'Td', 'delta']
dados_in = dict((k, None) for k in CHAVES_SIS)
st = dict((k, None) for k in CHAVES_SIS)

def limpar_sistema():
    for key in CHAVES_SIS:
        dados_in[key] = None
        st[key] = None

def resolver_sistema():
    for key in CHAVES_SIS:
        st[key] = dados_in[key]

    for _ in range(25):
        prog = False

        # --- Frequencias naturais nao amortecidas ---
        if st['wn'] is not None:
            if st['fn'] is None:
                st['fn'] = st['wn'] / TWO_PI
                prog = True
            if st['Tn'] is None and st['wn'] > EPS:
                st['Tn'] = TWO_PI / st['wn']
                prog = True
        elif st['fn'] is not None:
            st['wn'] = TWO_PI * st['fn']
            prog = True
        elif st['Tn'] is not None and st['Tn'] > EPS:
            st['wn'] = TWO_PI / st['Tn']
            prog = True

        # --- Massa, Rigidez e wn ---
        if st['m'] is not None and st['k'] is not None and st['wn'] is None:
            if st['m'] > EPS and st['k'] >= 0.0:
                st['wn'] = math.sqrt(st['k'] / st['m'])
                prog = True
        if st['m'] is not None and st['wn'] is not None and st['k'] is None:
            st['k'] = st['m'] * (st['wn'] ** 2)
            prog = True
        if st['k'] is not None and st['wn'] is not None and st['m'] is None:
            if st['wn'] > EPS:
                st['m'] = st['k'] / (st['wn'] ** 2)
                prog = True

        # --- Amortecimento critico ---
        if st['cc'] is None:
            if st['m'] is not None and st['wn'] is not None:
                st['cc'] = 2.0 * st['m'] * st['wn']
                prog = True
            elif st['m'] is not None and st['k'] is not None and st['m'] * st['k'] >= 0.0:
                st['cc'] = 2.0 * math.sqrt(st['m'] * st['k'])
                prog = True
            elif st['c'] is not None and st['xi'] is not None and st['xi'] > EPS:
                st['cc'] = st['c'] / st['xi']
                prog = True

        # --- c, cc e xi ---
        if st['c'] is not None and abs(st['c']) <= EPS and st['xi'] is None:
            st['xi'] = 0.0
            prog = True
        if st['xi'] is not None and abs(st['xi']) <= EPS and st['c'] is None:
            st['c'] = 0.0
            prog = True
        if st['c'] is not None and st['cc'] is not None and st['xi'] is None:
            if st['cc'] > EPS:
                st['xi'] = st['c'] / st['cc']
                prog = True
        if st['xi'] is not None and st['cc'] is not None and st['c'] is None:
            st['c'] = st['xi'] * st['cc']
            prog = True
        if st['cc'] is not None and st['wn'] is not None and st['m'] is None:
            if st['wn'] > EPS:
                st['m'] = st['cc'] / (2.0 * st['wn'])
                prog = True
        if st['cc'] is not None and st['m'] is not None and st['wn'] is None:
            if st['m'] > EPS:
                st['wn'] = st['cc'] / (2.0 * st['m'])
                prog = True

        # --- Frequencias amortecidas ---
        if st['wd'] is not None:
            if st['fd'] is None:
                st['fd'] = st['wd'] / TWO_PI
                prog = True
            if st['Td'] is None and st['wd'] > EPS:
                st['Td'] = TWO_PI / st['wd']
                prog = True
        elif st['fd'] is not None:
            st['wd'] = TWO_PI * st['fd']
            prog = True
        elif st['Td'] is not None and st['Td'] > EPS:
            st['wd'] = TWO_PI / st['Td']
            prog = True

        # --- Decremento logaritmico <-> xi ---
        if st['delta'] is not None and st['xi'] is None:
            if st['delta'] >= 0.0:
                st['xi'] = st['delta'] / math.sqrt(TWO_PI ** 2 + st['delta'] ** 2)
                prog = True
        if st['xi'] is not None and st['delta'] is None:
            if 0.0 <= st['xi'] < 1.0 - EPS:
                st['delta'] = (TWO_PI * st['xi']) / math.sqrt(1.0 - st['xi'] ** 2)
                prog = True

        # --- Relacao wd = wn * sqrt(1 - xi^2) ---
        if st['wn'] is not None and st['xi'] is not None and st['wd'] is None:
            if 0.0 <= st['xi'] < 1.0 - EPS:
                st['wd'] = st['wn'] * math.sqrt(1.0 - st['xi'] ** 2)
                prog = True
        if st['wd'] is not None and st['xi'] is not None and st['wn'] is None:
            if 0.0 <= st['xi'] < 1.0 - EPS:
                st['wn'] = st['wd'] / math.sqrt(1.0 - st['xi'] ** 2)
                prog = True
        if st['wd'] is not None and st['wn'] is not None and st['xi'] is None:
            if st['wn'] > EPS and st['wd'] <= st['wn'] + EPS:
                r = min(1.0, st['wd'] / st['wn'])
                st['xi'] = math.sqrt(max(0.0, 1.0 - r * r))
                prog = True

        if not prog:
            break

def classificar_sistema(xi):
    if xi is None:
        return "Indefinido"
    if abs(xi) <= EPS:
        return "Nao-amortecido (xi=0)"
    if xi < 1.0 - EPS:
        return "Sub-amortecido (0<xi<1)"
    if abs(xi - 1.0) <= EPS:
        return "Criticamente amort. (xi=1)"
    return "Sobre-amortecido (xi>1)"

# ==========================================
# MODULO 1: PARAMETROS DO SISTEMA
# ==========================================
def mostrar_sistema():
    resolver_sistema()
    print("\n--- [ PARAMETROS DO SISTEMA ] ---")
    print("m  = {0} | k  = {1}".format(fmt(st['m']), fmt(st['k'])))
    print("c  = {0} | cc = {1}".format(fmt(st['c']), fmt(st['cc'])))
    xi_pct = "---" if st['xi'] is None else "{0:.3g}%".format(st['xi'] * 100.0)
    print("xi = {0} ({1})".format(fmt(st['xi']), xi_pct))
    print("Tipo: {0}".format(classificar_sistema(st['xi'])))
    print("wn = {0} rad/s | fn = {1} Hz".format(fmt(st['wn']), fmt(st['fn'])))
    print("Tn = {0} s".format(fmt(st['Tn'])))
    if st['wd'] is not None:
        print("wd = {0} rad/s | fd = {1} Hz".format(fmt(st['wd']), fmt(st['fd'])))
        print("Td = {0} s | delta = {1}".format(fmt(st['Td']), fmt(st['delta'])))

    # Raizes da equacao caracteristica
    if st['wn'] is not None and st['xi'] is not None:
        wn, xi = st['wn'], st['xi']
        if abs(xi) <= EPS:
            print("s1,2 = +/- j*{0}".format(fmt(wn)))
        elif xi < 1.0 - EPS:
            re = -xi * wn
            im = wn * math.sqrt(1.0 - xi * xi)
            print("s1,2 = {0} +/- j*{1}".format(fmt(re), fmt(im)))
        elif abs(xi - 1.0) <= EPS:
            print("s1 = s2 = {0}".format(fmt(-wn)))
        else:
            alp = wn * math.sqrt(xi * xi - 1.0)
            s1 = -xi * wn + alp
            s2 = -xi * wn - alp
            print("s1 = {0} | s2 = {1}".format(fmt(s1), fmt(s2)))

def menu_sistema():
    while True:
        mostrar_sistema()
        print("\n1. Editar m, k, c (ou meq,keq,ceq)")
        print("2. Editar wn, fn, Tn")
        print("3. Editar xi, wd, fd, Td, delta")
        print("4. Limpar memoria")
        print("0. Voltar")
        opc = input("Opcao: ").strip()
        if opc == '0':
            break
        elif opc == '1':
            print("(Digite 'c' para limpar um campo)")
            dados_in['m'] = ler_input("Massa m / J [{0}]: ", dados_in['m'], True)
            dados_in['k'] = ler_input("Rigidez k / kt [{0}]: ", dados_in['k'], True)
            dados_in['c'] = ler_input("Amortec. c [{0}]: ", dados_in['c'], True)
        elif opc == '2':
            print("(Digite 'c' para limpar um campo)")
            dados_in['wn'] = ler_input("wn (rad/s) [{0}]: ", dados_in['wn'], True)
            dados_in['fn'] = ler_input("fn (Hz) [{0}]: ", dados_in['fn'], True)
            dados_in['Tn'] = ler_input("Tn (s) [{0}]: ", dados_in['Tn'], True)
        elif opc == '3':
            print("(Digite 'c' para limpar um campo)")
            dados_in['xi'] = ler_input("Razao xi (dec.) [{0}]: ", dados_in['xi'], True)
            dados_in['wd'] = ler_input("wd (rad/s) [{0}]: ", dados_in['wd'], True)
            dados_in['fd'] = ler_input("fd (Hz) [{0}]: ", dados_in['fd'], True)
            dados_in['Td'] = ler_input("Td (s) [{0}]: ", dados_in['Td'], True)
            dados_in['delta'] = ler_input("Dec. log delta [{0}]: ", dados_in['delta'], True)
        elif opc == '4':
            limpar_sistema()
            print("[ Memoria limpa! ]")
            aguardar()

# ==========================================
# MODULO 2: REGIME LIVRE (CAP. 3)
# ==========================================
def free_eval(wn, xi, x0, v0, t):
    if abs(xi) <= EPS:
        a1 = x0
        a2 = v0 / wn
        c_t = math.cos(wn * t)
        s_t = math.sin(wn * t)
        x = a1 * c_t + a2 * s_t
        v = -wn * a1 * s_t + wn * a2 * c_t
        a = -(wn ** 2) * x
        return x, v, a
    elif xi < 1.0 - EPS:
        wd = wn * math.sqrt(1.0 - xi * xi)
        a1 = x0
        a2 = (v0 + xi * wn * x0) / wd
        env = math.exp(-xi * wn * t)
        c_t = math.cos(wd * t)
        s_t = math.sin(wd * t)
        x = env * (a1 * c_t + a2 * s_t)
        v = env * ((-xi * wn * a1 + wd * a2) * c_t + (-xi * wn * a2 - wd * a1) * s_t)
        a = -2.0 * xi * wn * v - (wn ** 2) * x
        return x, v, a
    elif abs(xi - 1.0) <= EPS:
        a1 = x0
        a2p = v0 + wn * x0
        env = math.exp(-wn * t)
        x = (a1 + a2p * t) * env
        v = env * (a2p * (1.0 - wn * t) - a1 * wn)
        a = -2.0 * wn * v - (wn ** 2) * x
        return x, v, a
    else:
        alp = wn * math.sqrt(xi * xi - 1.0)
        s1 = -xi * wn + alp
        s2 = -xi * wn - alp
        c1 = (x0 * (xi * wn + alp) + v0) / (2.0 * alp)
        c2 = (-x0 * (xi * wn - alp) - v0) / (2.0 * alp)
        e1 = math.exp(s1 * t)
        e2 = math.exp(s2 * t)
        x = c1 * e1 + c2 * e2
        v = c1 * s1 * e1 + c2 * s2 * e2
        a = c1 * (s1 ** 2) * e1 + c2 * (s2 ** 2) * e2
        return x, v, a

def calc_resposta_livre():
    resolver_sistema()
    if st['wn'] is None or st['xi'] is None:
        print("\n[!] Defina wn e xi no Modulo 1.")
        aguardar()
        return

    wn, xi = st['wn'], st['xi']
    print("\n--- [ RESPOSTA LIVRE x(t) ] ---")
    print("Regime: {0}".format(classificar_sistema(xi)))
    x0 = ler_input("Desloc. inicial x0 [{0}]: ", 0.0)
    v0 = ler_input("Veloc. inicial v0  [{0}]: ", 0.0)

    if abs(xi) <= EPS:
        a1 = x0
        a2 = v0 / wn
        amp = math.sqrt(a1 * a1 + a2 * a2)
        phi = math.atan2(a2, a1)
        print("\nx(t) = A1*cos(wn*t) + A2*sin(wn*t)")
        print("     = A*cos(wn*t - phi)")
        print("A1  = {0} | A2 = {1}".format(fmt(a1), fmt(a2)))
        print("A   = {0}".format(fmt(amp)))
        print("phi = {0} rad ({1} deg)".format(fmt(phi), fmt(math.degrees(phi))))
    elif xi < 1.0 - EPS:
        wd = wn * math.sqrt(1.0 - xi * xi)
        a1 = x0
        a2 = (v0 + xi * wn * x0) / wd
        amp = math.sqrt(a1 * a1 + a2 * a2)
        phi = math.atan2(a2, a1)
        psi = math.atan(math.sqrt(1.0 - xi * xi) / xi)
        print("\nx(t) = A*exp(-xi*wn*t)*cos(wd*t-phi)")
        print("xi*wn = {0} | wd = {1}".format(fmt(xi * wn), fmt(wd)))
        print("A1  = {0} | A2 = {1}".format(fmt(a1), fmt(a2)))
        print("A   = {0}".format(fmt(amp)))
        print("phi = {0} rad ({1} deg)".format(fmt(phi), fmt(math.degrees(phi))))
        print("psi(vel) = {0} rad ({1} deg)".format(fmt(psi), fmt(math.degrees(psi))))

        # Primeiro instante x(t)=0 e primeiro extremo v(t)=0 (t > 0)
        n = -5
        t_zero = None
        while n < 10:
            tz = ((2 * n - 1) * PI / 2.0 + phi) / wd
            if tz > EPS:
                t_zero = tz
                break
            n += 1
        ang_m = math.atan(-xi / math.sqrt(1.0 - xi * xi))
        n = -5
        t_ext = None
        while n < 10:
            te = (ang_m + phi + n * PI) / wd
            if te > EPS:
                t_ext = te
                break
            n += 1
        if t_zero is not None:
            print("1o zero x=0 : t = {0} s".format(fmt(t_zero)))
        if t_ext is not None:
            xe, _, _ = free_eval(wn, xi, x0, v0, t_ext)
            print("1o ext. v=0 : t = {0} s".format(fmt(t_ext)))
            print("  x(t_ext)  = {0}".format(fmt(xe)))
    elif abs(xi - 1.0) <= EPS:
        a1 = x0
        a2p = v0 + wn * x0
        print("\nx(t) = (A1 + A2'*t)*exp(-wn*t)")
        print("A1  = {0} | A2' = {1}".format(fmt(a1), fmt(a2p)))
        if abs(a2p) > EPS:
            te = (1.0 / wn) - (a1 / a2p)
            if te > EPS:
                xe, _, _ = free_eval(wn, xi, x0, v0, te)
                print("Extremo v=0 : t = {0} s, x = {1}".format(fmt(te), fmt(xe)))
    else:
        alp = wn * math.sqrt(xi * xi - 1.0)
        s1 = -xi * wn + alp
        s2 = -xi * wn - alp
        c1 = (x0 * (xi * wn + alp) + v0) / (2.0 * alp)
        c2 = (-x0 * (xi * wn - alp) - v0) / (2.0 * alp)
        a1 = x0
        a2 = (xi * wn * x0 + v0) / alp
        print("\nx(t) = C1*exp(s1*t) + C2*exp(s2*t)")
        print("s1 = {0} | s2 = {1}".format(fmt(s1), fmt(s2)))
        print("C1 = {0} | C2 = {1}".format(fmt(c1), fmt(c2)))
        print("Forma Hiperbolica (cosh/sinh):")
        print("A1 = {0} | A2 = {1}".format(fmt(a1), fmt(a2)))
        print("wn*sqrt(xi^2-1) = {0}".format(fmt(alp)))

    while True:
        t_val = ler_input("\nAvaliar em t (s) [Enter=sair]: ", None)
        if t_val is None:
            break
        x, v, a = free_eval(wn, xi, x0, v0, t_val)
        print("x({0}) = {1}".format(fmt(t_val), fmt(x)))
        print("v({0}) = {1}".format(fmt(t_val), fmt(v)))
        print("a({0}) = {1}".format(fmt(t_val), fmt(a)))

def calc_decremento_log():
    while True:
        print("\n--- [ DECREMENTO LOGARITMICO ] ---")
        print("1. A partir de 2 picos (x1, xN, N)")
        print("2. Regressao linear (varios picos)")
        print("3. Ciclos N p/ reduzir amplitude")
        print("0. Voltar")
        opc = input("Opcao: ").strip()
        if opc == '0':
            break
        elif opc == '1':
            x1 = ler_input("Amplitude x(t1) [{0}]: ", None)
            xN = ler_input("Amplitude x(t1+NT) [{0}]: ", None)
            N = ler_input("Num. de periodos N [{0}]: ", 1.0)
            if x1 is None or xN is None or N is None or N <= 0 or x1 * xN <= 0:
                print("[!] Dados invalidos (x1 e xN devem ter mesmo sinal).")
                aguardar()
                continue
            delta = (1.0 / N) * math.log(x1 / xN)
            xi_ex = delta / math.sqrt(TWO_PI ** 2 + delta ** 2)
            xi_ap = delta / TWO_PI
            print("\ndelta   = {0}".format(fmt(delta)))
            print("xi exat = {0} ({1:.3g}%)".format(fmt(xi_ex), xi_ex * 100.0))
            print("xi aprox= {0} ({1:.3g}%)".format(fmt(xi_ap), xi_ap * 100.0))
            if xi_ap > EPS:
                print("Razao xi/xi_ap = {0}".format(fmt(xi_ex / xi_ap)))
            td = ler_input("Periodo Td (s) [opcional]: ", None)
            if td is not None and td > EPS:
                wd = TWO_PI / td
                wn = wd / math.sqrt(1.0 - xi_ex * xi_ex)
                print("wd = {0} | wn = {1} rad/s".format(fmt(wd), fmt(wn)))
                print("fd = {0} | fn = {1} Hz".format(fmt(wd / TWO_PI), fmt(wn / TWO_PI)))
            if input("\nGuardar xi no Sistema? (s/n) [n]: ").lower() == 's':
                dados_in['xi'] = xi_ex
                dados_in['delta'] = None
                if td is not None and td > EPS:
                    dados_in['Td'] = td
                resolver_sistema()
                print("[ Atualizado no Modulo 1! ]")
            aguardar()
        elif opc == '2':
            print("Insira amplitudes separadas por espaco")
            print("(corresp. a N = 0, 1, 2, ...):")
            linha = input("Picos: ").strip()
            try:
                vals = [float(s) for s in linha.replace(',', ' ').split()]
            except ValueError:
                vals = []
            if len(vals) < 2 or any(v <= 0 for v in vals):
                print("[!] Minimo 2 valores positivos.")
                aguardar()
                continue
            n_pts = len(vals)
            xs = [float(i) for i in range(n_pts)]
            ys = [math.log(v) for v in vals]
            mx = sum(xs) / n_pts
            my = sum(ys) / n_pts
            sxx = sum((x - mx) ** 2 for x in xs)
            sxy = sum((xs[i] - mx) * (ys[i] - my) for i in range(n_pts))
            slope = sxy / sxx
            delta = -slope
            xi_ex = delta / math.sqrt(TWO_PI ** 2 + delta ** 2)
            print("\nDeclive (-delta) = {0}".format(fmt(slope)))
            print("delta   = {0}".format(fmt(delta)))
            print("xi exat = {0} ({1:.3g}%)".format(fmt(xi_ex), xi_ex * 100.0))
            if input("\nGuardar xi no Sistema? (s/n) [n]: ").lower() == 's':
                dados_in['xi'] = xi_ex
                dados_in['delta'] = None
                resolver_sistema()
                print("[ Atualizado no Modulo 1! ]")
            aguardar()
        elif opc == '3':
            resolver_sistema()
            xi = ler_input("Razao xi [{0}]: ", st['xi'])
            red = ler_input("Reducao desejada (%) [{0}]: ", 50.0)
            if xi is None or xi <= 0 or xi >= 1 or red is None or red <= 0 or red >= 100:
                print("[!] Requer 0<xi<1 e 0<red<100.")
                aguardar()
                continue
            delta = TWO_PI * xi / math.sqrt(1.0 - xi * xi)
            razao = 1.0 / (1.0 - red / 100.0)
            N_ciclos = math.log(razao) / delta
            print("\ndelta = {0}".format(fmt(delta)))
            print("N ciclos p/ -{0:.3g}% = {1}".format(red, fmt(N_ciclos)))
            if st['Td'] is not None:
                print("Tempo aprox. = {0} s".format(fmt(N_ciclos * st['Td'])))
            aguardar()

def menu_livre():
    while True:
        print("\n--- [ CAP. 3: REGIME LIVRE ] ---")
        print("1. Resposta livre x(t), v(t), a(t)")
        print("2. Decremento logaritmico")
        print("0. Voltar")
        opc = input("Opcao: ").strip()
        if opc == '0':
            break
        elif opc == '1':
            calc_resposta_livre()
        elif opc == '2':
            calc_decremento_log()

# ==========================================
# MODULO 3: REGIME HARMONICO (CAP. 4)
# ==========================================
def calc_mu_phi(beta, xi):
    d1 = 1.0 - beta * beta
    d2 = 2.0 * xi * beta
    den = math.sqrt(d1 * d1 + d2 * d2)
    mu = None if den < EPS else (1.0 / den)
    phi = math.atan2(d2, d1)
    if phi < 0.0:
        phi += PI
    return mu, phi

def calc_harm_ativa():
    resolver_sistema()
    xi = ler_input("Razao xi [{0}]: ", st['xi'])
    if xi is None:
        print("[!] xi obrigatorio.")
        aguardar()
        return
    w, beta = ler_freq_exc(st['wn'])
    if beta is None:
        print("[!] Defina wn no Modulo 1 ou insira beta.")
        aguardar()
        return
    F = ler_input("Amplitude forca F (N) [opc]: ", None)
    k = st['k']

    mu, phi = calc_mu_phi(beta, xi)
    num_tr = math.sqrt(1.0 + (2.0 * xi * beta) ** 2)
    tr = None if mu is None else (num_tr * mu)
    gamma = math.atan2(-2.0 * xi * beta, 1.0)
    psi_ft = phi + gamma

    print("\n[ RESPOSTA ESTACIONARIA ATIVA ]")
    print("beta = {0} | xi = {1}".format(fmt(beta), fmt(xi)))
    print("mu (FAD) = {0}".format("INF" if mu is None else fmt(mu)))
    print("phi = {0} rad ({1} deg)".format(fmt(phi), fmt(math.degrees(phi))))

    Xs = (F / k) if (F is not None and k is not None and abs(k) > EPS) else None
    X = (Xs * mu) if (Xs is not None and mu is not None) else None
    if Xs is not None:
        print("Xs (F/k) = {0}".format(fmt(Xs)))
    if X is not None:
        print("X(w) = {0}".format(fmt(X)))
        if w is not None:
            print("V_max(wX) = {0} | A_max = {1}".format(fmt(w * X), fmt(w * w * X)))
        den2 = (1.0 - beta * beta) ** 2 + (2.0 * xi * beta) ** 2
        if den2 > EPS:
            b1 = Xs * (1.0 - beta * beta) / den2
            b2 = Xs * (2.0 * xi * beta) / den2
            print("B1 = {0} | B2 = {1}".format(fmt(b1), fmt(b2)))

    print("\n[ TRANSMISSIBILIDADE DE FORCA ]")
    print("TR (FT/F) = {0}".format("INF" if tr is None else fmt(tr)))
    print("gamma = {0} deg | psi = {1} deg".format(fmt(math.degrees(gamma)), fmt(math.degrees(psi_ft))))
    if F is not None and tr is not None:
        print("FT = {0} N".format(fmt(F * tr)))
    if beta > math.sqrt(2.0):
        print("Estado: ISOLAMENTO (beta > sqrt(2))")
    else:
        print("Estado: AMPLIFICACAO (TR >= 1)")

    # Ressonancia e casos especiais
    if xi < math.sqrt(2.0) / 2.0:
        br = math.sqrt(1.0 - 2.0 * xi * xi)
        print("\n[ PICO DE RESSONANCIA ]")
        print("beta_r = {0}".format(fmt(br)))
        if st['wn'] is not None:
            print("wr = {0} rad/s".format(fmt(st['wn'] * br)))
        if xi > EPS:
            mu_max = 1.0 / (2.0 * xi * math.sqrt(1.0 - xi * xi))
            print("mu_max = {0} | mu(b=1) = {1}".format(fmt(mu_max), fmt(1.0 / (2.0 * xi))))
    else:
        print("\n[ Sem pico de ressonancia: xi >= 0.707 ]")

    if abs(xi) <= EPS and st['wn'] is not None and w is not None:
        if abs(w - st['wn']) > EPS:
            tb = TWO_PI / abs(st['wn'] - w)
            print("Batimento (xi=0): Tb = {0} s".format(fmt(tb)))
        elif Xs is not None:
            print("Ressonancia (xi=0): +Xs*pi = {0}/ciclo".format(fmt(Xs * PI)))

    # Opcional: Resposta total com condicoes iniciais
    if st['wn'] is not None and w is not None and Xs is not None and xi < 1.0 - EPS:
        if input("\nCalcular resp. total (CI)? (s/n) [n]: ").lower() == 's':
            wn = st['wn']
            x0 = ler_input("x0 [{0}]: ", 0.0)
            v0 = ler_input("v0 [{0}]: ", 0.0)
            if abs(xi) <= EPS and abs(beta - 1.0) <= EPS:
                print("Ressonancia nao amortecida (Eq 4.69)")
                while True:
                    t = ler_input("t (s) [Enter=sair]: ", None)
                    if t is None:
                        break
                    xt = x0 * math.cos(wn * t) + (v0 / wn) * math.sin(wn * t) + 0.5 * Xs * wn * t * math.sin(wn * t)
                    print("x({0}) = {1}".format(fmt(t), fmt(xt)))
            else:
                den2 = (1.0 - beta * beta) ** 2 + (2.0 * xi * beta) ** 2
                b1 = Xs * (1.0 - beta * beta) / den2
                b2 = Xs * (2.0 * xi * beta) / den2
                wd = wn * math.sqrt(1.0 - xi * xi)
                a1 = x0 - b1
                a2 = (v0 - w * b2 + xi * wn * a1) / wd
                print("Transitorio: A1 = {0} | A2 = {1}".format(fmt(a1), fmt(a2)))
                while True:
                    t = ler_input("t (s) [Enter=sair]: ", None)
                    if t is None:
                        break
                    xh = math.exp(-xi * wn * t) * (a1 * math.cos(wd * t) + a2 * math.sin(wd * t))
                    xp = b1 * math.cos(w * t) + b2 * math.sin(w * t)
                    print("xh={0} | xp={1} | x={2}".format(fmt(xh), fmt(xp), fmt(xh + xp)))
    else:
        aguardar()

def calc_harm_base():
    resolver_sistema()
    xi = ler_input("Razao xi [{0}]: ", st['xi'])
    if xi is None:
        print("[!] xi obrigatorio.")
        aguardar()
        return
    w, beta = ler_freq_exc(st['wn'])
    if beta is None:
        print("[!] Defina wn ou insira beta.")
        aguardar()
        return
    Y = ler_input("Amplitude base Y (m) [opc]: ", None)

    mu, phi = calc_mu_phi(beta, xi)
    num_tr = math.sqrt(1.0 + (2.0 * xi * beta) ** 2)
    tr = None if mu is None else (num_tr * mu)
    tr_r = None if mu is None else ((beta * beta) * mu)
    gamma = math.atan2(-2.0 * xi * beta, 1.0)
    psi = phi + gamma

    print("\n[ EXCITACAO HARMONICA DA BASE ]")
    print("beta = {0} | xi = {1}".format(fmt(beta), fmt(xi)))
    print("TR abs (X/Y) = {0}".format("INF" if tr is None else fmt(tr)))
    print("Fase psi     = {0} rad ({1} deg)".format(fmt(psi), fmt(math.degrees(psi))))
    print("TR rel (Z/Y) = {0}".format("INF" if tr_r is None else fmt(tr_r)))
    print("Fase phi(rel)= {0} rad ({1} deg)".format(fmt(phi), fmt(math.degrees(phi))))
    if tr is not None:
        ft_ky = (beta * beta) * tr
        print("FT / (k*Y)   = {0}".format(fmt(ft_ky)))
    if Y is not None and tr is not None:
        X = Y * tr
        Z = Y * tr_r
        print("X(w) abs = {0} | Z(w) rel = {1}".format(fmt(X), fmt(Z)))
        if st['k'] is not None:
            print("FT base  = {0} N".format(fmt(st['k'] * Y * beta * beta * tr)))

    if xi > EPS:
        br = (1.0 / (2.0 * xi)) * math.sqrt(math.sqrt(1.0 + 8.0 * xi * xi) - 1.0)
        mu_p, _ = calc_mu_phi(br, xi)
        tr_max = math.sqrt(1.0 + (2.0 * xi * br) ** 2) * mu_p
        print("\nPico TR abs: beta_r = {0}".format(fmt(br)))
        print("             TR_max = {0}".format(fmt(tr_max)))
    aguardar()

def calc_desequilibrio():
    resolver_sistema()
    xi = ler_input("Razao xi [{0}]: ", st['xi'])
    if xi is None:
        print("[!] xi obrigatorio.")
        aguardar()
        return
    w, beta = ler_freq_exc(st['wn'])
    if beta is None:
        print("[!] Defina wn ou insira beta.")
        aguardar()
        return
    m0 = ler_input("Massa excentrica m0 (kg) [opc]: ", None)
    e = ler_input("Excentricidade e (m) [opc]: ", None)
    m0e = (m0 * e) if (m0 is not None and e is not None) else ler_input("Ou produto m0*e (kg.m) [opc]: ", None)

    mu, phi = calc_mu_phi(beta, xi)
    adim = None if mu is None else (beta * beta * mu)
    tr = None if mu is None else (math.sqrt(1.0 + (2.0 * xi * beta) ** 2) * mu)

    print("\n[ DESEQUILIBRIO EM ROTACAO ]")
    print("beta = {0} | xi = {1}".format(fmt(beta), fmt(xi)))
    print("m*X/(m0*e) = {0}".format("INF" if adim is None else fmt(adim)))
    print("phi = {0} rad ({1} deg)".format(fmt(phi), fmt(math.degrees(phi))))
    if m0e is not None:
        if w is not None:
            feq = m0e * w * w
            print("Forca centr. Feq = {0} N".format(fmt(feq)))
            if tr is not None:
                print("Forca transm. FT = {0} N (TR={1})".format(fmt(feq * tr), fmt(tr)))
        if st['m'] is not None and adim is not None:
            X = (m0e / st['m']) * adim
            print("Amplitude X(w)   = {0}".format(fmt(X)))

    if xi < math.sqrt(2.0) / 2.0:
        bp = 1.0 / math.sqrt(1.0 - 2.0 * xi * xi)
        print("\nPico: beta_p = {0}".format(fmt(bp)))
        if xi > EPS:
            vmax = 1.0 / (2.0 * xi * math.sqrt(1.0 - xi * xi))
            print("  (mX/m0e)_max = {0}".format(fmt(vmax)))
    aguardar()


def calc_frf():
    resolver_sistema()
    if st['m'] is None or st['k'] is None or st['c'] is None:
        print("\n[!] Defina m, k e c no Modulo 1.")
        aguardar()
        return
    m, k, c = st['m'], st['k'], st['c']
    w, _ = ler_freq_exc(st['wn'])
    if w is None:
        return

    km = k - w * w * m
    wc = w * c
    den = km * km + wc * wc
    if den < EPS:
        print("\n[!] Singularidade (ressonancia sem amort.).")
        aguardar()
        return
    sqrt_den = math.sqrt(den)

    # Receptancia alpha(jw)
    a_re = km / den
    a_im = -wc / den
    a_mag = 1.0 / sqrt_den
    phi_lag = math.atan2(wc, km)
    if phi_lag < 0.0:
        phi_lag += PI

    # Mobilidade Y(jw) = jw * alpha
    y_re = (w * w * c) / den
    y_im = (w * km) / den
    y_mag = w / sqrt_den
    y_ph = math.atan2(y_im, y_re)

    # Acelerancia A(jw) = -w^2 * alpha
    ac_re = -(w * w * km) / den
    ac_im = (w ** 3 * c) / den
    ac_mag = (w * w) / sqrt_den
    ac_ph = math.atan2(ac_im, ac_re)

    print("\n[ FRF em w = {0} rad/s ]".format(fmt(w)))
    print("Receptancia alpha(jw):")
    print("  Re={0} | Im={1}".format(fmt(a_re), fmt(a_im)))
    print("  |a|={0} | phi={1} deg".format(fmt(a_mag), fmt(math.degrees(phi_lag))))

    print("Mobilidade Y(jw):")
    print("  Re={0} | Im={1}".format(fmt(y_re), fmt(y_im)))
    print("  |Y|={0} | arg={1} deg".format(fmt(y_mag), fmt(math.degrees(y_ph))))
    if c > EPS:
        print("  Circ. Nyquist: xc={0}, r={0}".format(fmt(1.0 / (2.0 * c))))

    print("Acelerancia A(jw):")
    print("  Re={0} | Im={1}".format(fmt(ac_re), fmt(ac_im)))
    print("  |A|={0} | arg={1} deg".format(fmt(ac_mag), fmt(math.degrees(ac_ph))))
    aguardar()

def menu_harmonico():
    while True:
        print("\n--- [ CAP. 4: REGIME HARMONICO ] ---")
        print("1. Excitacao Ativa (Forca e TR)")
        print("2. Excitacao Passiva (Base Movel)")
        print("3. Desequilibrio em Rotacao")
        print("4. FRF (Recept./Mobil./Aceler.)")
        print("0. Voltar")
        opc = input("Opcao: ").strip()
        if opc == '0':
            break
        elif opc == '1':
            calc_harm_ativa()
        elif opc == '2':
            calc_harm_base()
        elif opc == '3':
            calc_desequilibrio()
        elif opc == '5':
            calc_frf()

# ==========================================
# MODULO 4: REGIME PERIODICO (CAP. 5)
# ==========================================
def menu_periodico():
    resolver_sistema()
    print("\n--- [ CAP. 5: REGIME PERIODICO ] ---")
    xi = ler_input("Razao xi [{0}]: ", st['xi'])
    if xi is None:
        print("[!] xi obrigatorio.")
        aguardar()
        return
    w, beta = ler_freq_exc(st['wn'])
    if beta is None:
        print("[!] Defina wn ou insira beta fundamental.")
        aguardar()
        return
    k = ler_input("Rigidez k (1 p/ adim. Xp/Xs) [{0}]: ", st['k'] if st['k'] is not None else 1.0)
    if k is None or abs(k) < EPS:
        k = 1.0

    print("\n1. Inserir harmonicos (p, Fp, psi_p)")
    print("2. Onda quadrada +/-F (Ex. Cap. 5)")
    modo = input("Modo [1]: ").strip()

    harm = []
    F0 = 0.0
    if modo == '2':
        F = ler_input("Amplitude F (1 p/ razao) [{0}]: ", 1.0)
        p_max = int(ler_input("Ultimo harmonico p_max [{0}]: ", 9.0))
        for p in range(1, p_max + 1):
            if p % 2 == 1:
                fp = 4.0 * F / (p * PI)
                psi_p = 0.0 if ((p - 1) // 2) % 2 == 0 else PI
                harm.append((p, fp, psi_p))
    else:
        F0 = ler_input("Termo medio F0 (de F0/2) [{0}]: ", 0.0)
        n_h = int(ler_input("Numero de harmonicos [{0}]: ", 3.0))
        for i in range(n_h):
            print("Harmonico #{0}:".format(i + 1))
            p = int(ler_input("  Ordem p [{0}]: ", float(i + 1)))
            fp = ler_input("  Amp. Fp [{0}]: ", 0.0)
            ps = ler_input("  Fase psi_p (deg) [{0}]: ", 0.0)
            harm.append((p, fp, math.radians(ps)))

    x0_est = F0 / (2.0 * k)
    x_bound = abs(x0_est)
    res_harm = []
    print("\n[ ESPECTRO DE RESPOSTA ]")
    print("x0 (medio) = {0}".format(fmt(x0_est)))
    print("p | beta_p | mu_p | Xp | phi(deg)")
    for p, fp, psi_p in harm:
        bp = p * beta
        mu_p, phi_p = calc_mu_phi(bp, xi)
        xp = (fp / k) * mu_p if mu_p is not None else None
        if xp is not None:
            x_bound += abs(xp)
        res_harm.append((p, xp, psi_p, phi_p))
        print("{0} | {1} | {2} | {3} | {4}".format(
            p, fmt(bp, 3), "INF" if mu_p is None else fmt(mu_p, 3),
            "INF" if xp is None else fmt(xp, 4), fmt(math.degrees(phi_p), 3)
        ))
    print("\nLimite sup. x_max <= {0}".format(fmt(x_bound)))

    if w is not None:
        while True:
            t = ler_input("\nAvaliar x(t) em t (s) [Enter=sair]: ", None)
            if t is None:
                break
            xt = x0_est
            for p, xp, psi_p, phi_p in res_harm:
                if xp is not None:
                    xt += xp * math.cos(p * w * t - psi_p - phi_p)
            print("x({0}) = {1}".format(fmt(t), fmt(xt)))
    else:
        aguardar()

# ==========================================
# MODULO 5: REGIME TRANSIENTE (CAP. 6)
# ==========================================
def h_impulso(m, wn, xi, tau):
    if tau < 0.0:
        return 0.0
    if abs(xi) <= EPS:
        return math.sin(wn * tau) / (m * wn)
    elif xi < 1.0 - EPS:
        wd = wn * math.sqrt(1.0 - xi * xi)
        return math.exp(-xi * wn * tau) * math.sin(wd * tau) / (m * wd)
    elif abs(xi - 1.0) <= EPS:
        return (tau / m) * math.exp(-wn * tau)
    else:
        alp = wn * math.sqrt(xi * xi - 1.0)
        s1 = -xi * wn + alp
        s2 = -xi * wn - alp
        return (math.exp(s1 * tau) - math.exp(s2 * tau)) / (2.0 * m * alp)

def step_unit(wn, xi, tau):
    if tau <= 0.0:
        return 0.0
    if abs(xi) <= EPS:
        return 1.0 - math.cos(wn * tau)
    elif xi < 1.0 - EPS:
        wd = wn * math.sqrt(1.0 - xi * xi)
        sq = math.sqrt(1.0 - xi * xi)
        return 1.0 - math.exp(-xi * wn * tau) * (math.cos(wd * tau) + (xi / sq) * math.sin(wd * tau))
    elif abs(xi - 1.0) <= EPS:
        return 1.0 - math.exp(-wn * tau) * (1.0 + wn * tau)
    else:
        alp = wn * math.sqrt(xi * xi - 1.0)
        s1 = -xi * wn + alp
        s2 = -xi * wn - alp
        return 1.0 - (s2 * math.exp(s1 * tau) - s1 * math.exp(s2 * tau)) / (s2 - s1)

def calc_impulso():
    resolver_sistema()
    if None in (st['m'], st['wn'], st['xi']):
        print("\n[!] Defina m, wn e xi no Modulo 1.")
        aguardar()
        return
    m, wn, xi = st['m'], st['wn'], st['xi']
    print("\n--- [ RESPOSTA A IMPULSO ] ---")
    F_imp = ler_input("Impulso F_til (N.s) [{0}]: ", 1.0)
    tau = ler_input("Instante aplicacao tau (s) [{0}]: ", 0.0)
    print("Veloc. equiv. v0 = F_til/m = {0}".format(fmt(F_imp / m)))
    if xi < 1.0 - EPS:
        wd = wn * math.sqrt(1.0 - xi * xi)
        t_pk = tau + (math.atan(math.sqrt(1.0 - xi * xi) / xi) / wd if xi > EPS else PI / (2.0 * wd))
        x_pk = F_imp * h_impulso(m, wn, xi, t_pk - tau)
        print("1o Pico: t = {0} s | x = {1}".format(fmt(t_pk), fmt(x_pk)))
    while True:
        t = ler_input("Avaliar em t (s) [Enter=sair]: ", None)
        if t is None:
            break
        h_val = h_impulso(m, wn, xi, t - tau)
        print("h(t-tau) = {0} | x(t) = {1}".format(fmt(h_val), fmt(F_imp * h_val)))

def calc_degrau_rect():
    resolver_sistema()
    if None in (st['k'], st['wn'], st['xi']):
        print("\n[!] Defina k, wn e xi no Modulo 1.")
        aguardar()
        return
    k, wn, xi = st['k'], st['wn'], st['xi']
    Tn = TWO_PI / wn
    print("\n--- [ DEGRAU / RECTANGULAR ] ---")
    F0 = ler_input("Amplitude F0 (N) [{0}]: ", 1.0)
    tc = ler_input("Duracao tc (0 = Degrau inf.) [{0}]: ", 0.0)
    Xs = F0 / k
    print("Desloc. estatico F0/k = {0}".format(fmt(Xs)))

    if tc > EPS:
        r = tc / Tn
        print("Razao tc/Tn = {0}".format(fmt(r)))
        if r >= 0.5:
            amp_nd = 2.0
            fase = "Fase I (t<=tc)"
        else:
            amp_nd = 2.0 * math.sin(PI * r)
            fase = "Fase II (t>tc)"
        print("Espectro choque (xi=0):")
        print("  xmax/(F0/k) = {0} ({1})".format(fmt(amp_nd), fase))
        print("  xmax        = {0}".format(fmt(Xs * amp_nd)))

    while True:
        t = ler_input("\nAvaliar x(t) em t (s) [Enter=sair]: ", None)
        if t is None:
            break
        if tc <= EPS or t <= tc:
            xt = Xs * step_unit(wn, xi, t)
        else:
            xt = Xs * (step_unit(wn, xi, t) - step_unit(wn, xi, t - tc))
        print("x({0}) = {1} | x/Xs = {2}".format(fmt(t), fmt(xt), fmt(xt / Xs)))

def meia_onda_eval(r, t_sobre_tc):
    # r = tc / Tn, u = t / tc; retorna x(t) / (F0/k) para xi=0
    if abs(r - 0.5) < 1e-6:
        if t_sobre_tc <= 1.0:
            th = PI * t_sobre_tc
            return 0.5 * (math.sin(th) - th * math.cos(th))
        else:
            return -0.5 * PI * math.cos(PI * t_sobre_tc)
    if t_sobre_tc <= 1.0:
        den = 1.0 - 1.0 / (4.0 * r * r)
        return (math.sin(PI * t_sobre_tc) - (1.0 / (2.0 * r)) * math.sin(TWO_PI * r * t_sobre_tc)) / den
    else:
        fac = r / (0.5 - 2.0 * r * r)
        return fac * (math.sin(TWO_PI * r * t_sobre_tc) + math.sin(TWO_PI * r * (t_sobre_tc - 1.0)))

def calc_meia_onda():
    resolver_sistema()
    print("\n--- [ CHOQUE MEIA ONDA SENO (xi=0) ] ---")
    tc = ler_input("Duracao tc (s) [{0}]: ", None)
    Tn = ler_input("Periodo Tn (s) [{0}]: ", st['Tn'])
    if tc is None or Tn is None or tc <= EPS or Tn <= EPS:
        print("[!] Requer tc > 0 e Tn > 0.")
        aguardar()
        return
    r = tc / Tn
    F0 = ler_input("Amplitude F0 (N) [opc]: ", None)
    Xs = (F0 / st['k']) if (F0 is not None and st['k'] is not None and abs(st['k']) > EPS) else None

    # Maximo Fase I (varrimento)
    max1 = 0.0
    u_max1 = 0.0
    for i in range(1, 201):
        u = i / 200.0
        val = abs(meia_onda_eval(r, u))
        if val > max1:
            max1 = val
            u_max1 = u
    # Maximo Fase II (analitico)
    if abs(r - 0.5) < 1e-6:
        max2 = PI / 2.0
    else:
        max2 = abs((2.0 * r * math.cos(PI * r)) / (0.5 - 2.0 * r * r))

    mx = max1 if max1 >= max2 else max2
    fase = "Fase I (t={0}s)".format(fmt(u_max1 * tc)) if max1 >= max2 else "Fase II (t>tc)"

    print("\ntc / Tn = {0}".format(fmt(r)))
    print("Max Fase I  : {0}".format(fmt(max1)))
    print("Max Fase II : {0}".format(fmt(max2)))
    print("Global xmax/Xs = {0} ({1})".format(fmt(mx), fase))
    if Xs is not None:
        print("xmax = {0}".format(fmt(mx * Xs)))

    while True:
        t = ler_input("\nAvaliar em t (s) [Enter=sair]: ", None)
        if t is None:
            break
        val_nd = meia_onda_eval(r, t / tc)
        if Xs is not None:
            print("x/Xs = {0} | x(t) = {1}".format(fmt(val_nd), fmt(val_nd * Xs)))
        else:
            print("x(t)/(F0/k) = {0}".format(fmt(val_nd)))

def calc_diferencas_finitas():
    resolver_sistema()
    if None in (st['m'], st['k'], st['c']):
        print("\n[!] Defina m, k e c no Modulo 1.")
        aguardar()
        return
    m, k, c = st['m'], st['k'], st['c']
    wn = st['wn']
    Tn = st['Tn']
    dt_cr = 2.0 / wn

    print("\n--- [ DIFERENCAS FINITAS CENTRADAS ] ---")
    print("Estabilidade: dt_cr = Tn/pi = {0} s".format(fmt(dt_cr)))
    print("Recomendado : Tn/10 = {0} s".format(fmt(Tn / 10.0)))

    dt = ler_input("Passo dt (s) [{0}]: ", Tn / 10.0)
    if dt is None or dt <= EPS:
        return
    if dt > dt_cr:
        print("[!] AVISO: dt > dt_cr (INSTAVEL!)")

    x0 = ler_input("x0 [{0}]: ", 0.0)
    v0 = ler_input("v0 [{0}]: ", 0.0)
    n_passos = int(ler_input("Num. de passos n [{0}]: ", 5.0))

    print("\nTipo de forca f(t):")
    print("1. Livre (f=0) | 2. Degrau/Rect")
    print("3. F*cos(w*t)  | 4. F*sin(w*t)")
    print("5. Valores manuais f0, f1, ...")
    tipo = input("Tipo [1]: ").strip()

    f_vals = []
    if tipo == '2':
        F0 = ler_input("F0 [{0}]: ", 1.0)
        tc = ler_input("tc (0=degrau) [{0}]: ", 0.0)
        for i in range(n_passos):
            ti = i * dt
            f_vals.append(F0 if (tc <= EPS or ti <= tc + EPS) else 0.0)
    elif tipo in ('3', '4'):
        F0 = ler_input("F0 [{0}]: ", 1.0)
        wf = ler_input("w (rad/s) [{0}]: ", wn)
        for i in range(n_passos):
            ti = i * dt
            f_vals.append(F0 * (math.cos(wf * ti) if tipo == '3' else math.sin(wf * ti)))
    elif tipo == '5':
        for i in range(n_passos):
            fv = ler_input("f(t={0:.3g}) [{{0}}]: ".format(i * dt), 0.0)
            f_vals.append(fv)
    else:
        f_vals = [0.0] * n_passos

    # A. Calculos preliminares (Sec. 6.6.3)
    a0 = 1.0 / (dt * dt)
    a1 = 1.0 / (2.0 * dt)
    a2 = 2.0 * a0
    a3 = 1.0 / a2
    acc0 = (f_vals[0] - c * v0 - k * x0) / m
    x_prev = x0 - dt * v0 + a3 * acc0
    m_eff = a0 * m + a1 * c
    ck = k - a2 * m
    cm = a0 * m - a1 * c

    print("\n[ CONSTANTES PRELIMINARES ]")
    print("a0 = {0} | a1 = {1}".format(fmt(a0), fmt(a1)))
    print("a2 = {0} | a3 = {1}".format(fmt(a2), fmt(a3)))
    print("acc0  = {0} | x(-dt) = {1}".format(fmt(acc0), fmt(x_prev)))
    print("m_eff = {0}".format(fmt(m_eff)))
    print("k-a2m = {0} | a0m-a1c = {1}".format(fmt(ck), fmt(cm)))
    aguardar("\n[Enter para tabela passo-a-passo...]")

    # B. Integracao passo-a-passo
    x_curr = x0
    max_abs = abs(x0)
    print("\ni | t | f | f_eff | x(t+dt)")
    for i in range(n_passos):
        ti = i * dt
        fi = f_vals[i]
        f_eff = fi - ck * x_curr - cm * x_prev
        x_next = f_eff / m_eff
        vi = a1 * (x_next - x_prev)
        ai = a0 * (x_prev - 2.0 * x_curr + x_next)
        if abs(x_next) > max_abs:
            max_abs = abs(x_next)
        print("{0} | {1} | {2} | {3} | {4}".format(
            i, fmt(ti, 3), fmt(fi, 3), fmt(f_eff, 4), fmt(x_next, 4)
        ))
        print("   x={0} v={1} a={2}".format(fmt(x_curr, 4), fmt(vi, 4), fmt(ai, 4)))
        x_prev = x_curr
        x_curr = x_next
        if (i + 1) % 4 == 0 and (i + 1) < n_passos:
            aguardar("[Enter p/ mais passos...]")

    print("\nMax |x| calculado = {0}".format(fmt(max_abs)))
    aguardar()

def menu_transiente():
    while True:
        print("\n--- [ CAP. 6: REGIME TRANSIENTE ] ---")
        print("1. Impulso (h(t) e x(t))")
        print("2. Degrau / Pulso Rectangular")
        print("3. Choque Meia Onda Seno (xi=0)")
        print("4. Diferencas Finitas Centradas")
        print("0. Voltar")
        opc = input("Opcao: ").strip()
        if opc == '0':
            break
        elif opc == '1':
            calc_impulso()
        elif opc == '2':
            calc_degrau_rect()
        elif opc == '3':
            calc_meia_onda()
        elif opc == '4':
            calc_diferencas_finitas()

# ==========================================
# MENU PRINCIPAL
# ==========================================
def main():
    while True:
        resolver_sistema()
        print("\n" + "=" * 32)
        print("  VIBRACOES MECANICAS - 1 GL")
        print("=" * 32)
        print("Sis: wn={0} | xi={1}".format(fmt(st['wn'], 3), fmt(st['xi'], 3)))
        print("-" * 32)
        print("1. Parametros do Sistema (Solver)")
        print("2. Regime Livre & Dec. Log. (C3)")
        print("3. Regime Harmonico & FRF   (C4)")
        print("4. Regime Periodico/Fourier (C5)")
        print("5. Regime Transiente & DFC  (C6)")
        print("0. Sair")

        opc = input("\nEscolha a opcao: ").strip()
        if opc == '1':
            menu_sistema()
        elif opc == '2':
            menu_livre()
        elif opc == '3':
            menu_harmonico()
        elif opc == '4':
            menu_periodico()
        elif opc == '5':
            menu_transiente()
        elif opc == '0':
            print("\nA encerrar...")
            break
        else:
            print("\n[!] Opcao invalida.")
            aguardar()

if __name__ == "__main__":
    main()