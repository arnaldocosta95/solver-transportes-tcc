import numpy as np
import random

# Valor infinitesimal para tratar degenerescência
EPSILON = 1e-9 

def balancear_problema(custos, oferta, demanda):
    c = np.array(custos, dtype=float)
    o = np.array(oferta, dtype=float)
    d = np.array(demanda, dtype=float)
    
    sum_o = np.sum(o)
    sum_d = np.sum(d)
    
    if sum_o > sum_d: 
        diff = sum_o - sum_d
        col_dummy = np.zeros((c.shape[0], 1))
        c = np.hstack((c, col_dummy))
        d = np.append(d, diff)
    elif sum_d > sum_o: 
        diff = sum_d - sum_o
        row_dummy = np.zeros((1, c.shape[1]))
        c = np.vstack((c, row_dummy))
        o = np.append(o, diff)
        
    return c, o, d


def gen_noroeste(c, o, d):
    aloc = np.zeros_like(c)
    of_rest, dem_rest = o.copy(), d.copy()
    mask_r = [False] * len(o)
    mask_c = [False] * len(d)
    
    i, j = 0, 0
    while i < len(o) and j < len(d):
        qtd = min(of_rest[i], dem_rest[j])
        aloc[i, j] = qtd
        of_rest[i] -= qtd
        dem_rest[j] -= qtd
        
        info = f"1. POSIÇÃO: Canto Noroeste atual ({i+1}, {j+1}).\n"
        info += f"2. ALOCAÇÃO: Mínimo entre Oferta ({of_rest[i]+qtd}) e Demanda ({dem_rest[j]+qtd}) = {qtd}."
        
        move_i, move_j = False, False
        
        # Lógica para evitar eliminar linha e coluna ao mesmo tempo prematuramente
        # Mas se acontecer, gera degenerescência (que será tratada no MODI)
        if of_rest[i] == 0 and i < len(o):
            info += "\n3. ELIMINAÇÃO: Oferta da linha esgotada. Riscamos a Linha."
            mask_r[i] = True
            move_i = True
        
        if dem_rest[j] == 0 and j < len(d):
            if move_i and (i < len(o)-1 or j < len(d)-1):
                info += "\n   (Nota: Demanda também zerou, mas movemos apenas a linha para manter a ordem)."
            else:
                info += "\n3. ELIMINAÇÃO: Demanda atendida. Riscamos a Coluna."
                mask_c[j] = True
                move_j = True
        
        yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info, (i, j), (list(mask_r), list(mask_c)), {})
        
        if move_i: i += 1
        elif move_j: j += 1
        else: break 
        
    custo_total = np.sum(aloc * c)
    info_fim = f"RESOLUÇÃO CONCLUÍDA.\nTodas as demandas atendidas.\n\nCUSTO TOTAL: {custo_total:.2f}"
    yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info_fim, (-1,-1), (list(mask_r), list(mask_c)), {})

def gen_minimo(c, o, d):
    aloc = np.zeros_like(c)
    of_rest, dem_rest = o.copy(), d.copy()
    mask_r = [False] * len(o)
    mask_c = [False] * len(d)
    
    while np.sum(of_rest) > 0 and np.sum(dem_rest) > 0:
        min_val = np.inf
        cell = (-1, -1)
        for i in range(len(o)):
            for j in range(len(d)):
                if not mask_r[i] and not mask_c[j]:
                    if c[i, j] < min_val:
                        min_val = c[i, j]
                        cell = (i, j)
        
        if cell == (-1, -1): break
        
        i, j = cell
        qtd = min(of_rest[i], dem_rest[j])
        aloc[i, j] = qtd
        of_rest[i] -= qtd
        dem_rest[j] -= qtd
        
        info = f"1. BUSCA: Menor custo global não riscado é {min_val} em ({i+1}, {j+1}).\n"
        info += f"2. ALOCAÇÃO: Máximo possível ({qtd})."
        
        if of_rest[i] == 0:
            info += "\n3. ELIMINAÇÃO: Oferta esgotada. Riscamos a Linha."
            mask_r[i] = True
        if dem_rest[j] == 0:
            info += "\n3. ELIMINAÇÃO: Demanda atendida. Riscamos a Coluna."
            mask_c[j] = True
            
        yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info, cell, (list(mask_r), list(mask_c)), {})

    custo_total = np.sum(aloc * c)
    info_fim = f"RESOLUÇÃO CONCLUÍDA (MÍNIMO).\n\nCUSTO TOTAL: {custo_total:.2f}"
    yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info_fim, (-1,-1), (list(mask_r), list(mask_c)), {})

def gen_vogel(c, o, d):
    aloc = np.zeros_like(c)
    of_rest, dem_rest = o.copy(), d.copy()
    mask_r = [False] * len(o)
    mask_c = [False] * len(d)
    
    while np.sum(of_rest) > 0 and np.sum(dem_rest) > 0:
        pen_r, pen_c = [-1]*len(o), [-1]*len(d)
        
        for i in range(len(o)):
            if not mask_r[i]:
                row = [c[i,j] for j in range(len(d)) if not mask_c[j]]
                if len(row) >= 2:
                    s = sorted(row)
                    pen_r[i] = s[1] - s[0]
                elif len(row) == 1: pen_r[i] = row[0]
        
        for j in range(len(d)):
            if not mask_c[j]:
                col = [c[i,j] for i in range(len(o)) if not mask_r[i]]
                if len(col) >= 2:
                    s = sorted(col)
                    pen_c[j] = s[1] - s[0]
                elif len(col) == 1: pen_c[j] = col[0]

        info_pen = "1. CÁLCULO DAS PENALIDADES (Vermelho).\n"
        info_pen += "Diferença entre os 2 menores custos de cada fila."
        yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info_pen, (-1,-1), (list(mask_r), list(mask_c)), {"pen_row": pen_r, "pen_col": pen_c})

        max_p = -1
        is_row = True
        idx = -1
        
        for i, p in enumerate(pen_r):
            if p > max_p: max_p = p; idx = i; is_row = True
        for j, p in enumerate(pen_c):
            if p > max_p: max_p = p; idx = j; is_row = False
            
        if idx == -1: break
        
        best_cell = (-1, -1)
        min_cost = np.inf
        
        if is_row:
            info = f"2. ESCOLHA: Maior Penalidade ({max_p}) na Linha {idx+1}.\n"
            info += "3. ALOCAÇÃO: Escolhemos a célula mais barata desta linha."
            for j in range(len(d)):
                if not mask_c[j] and c[idx, j] < min_cost:
                    min_cost = c[idx, j]; best_cell = (idx, j)
        else:
            info = f"2. ESCOLHA: Maior Penalidade ({max_p}) na Coluna {idx+1}.\n"
            info += "3. ALOCAÇÃO: Escolhemos a célula mais barata desta coluna."
            for i in range(len(o)):
                if not mask_r[i] and c[i, idx] < min_cost:
                    min_cost = c[i, idx]; best_cell = (i, idx)
                    
        i, j = best_cell
        qtd = min(of_rest[i], dem_rest[j])
        aloc[i, j] = qtd
        of_rest[i] -= qtd
        dem_rest[j] -= qtd
        
        if of_rest[i] == 0: 
            mask_r[i] = True
            info += "\n4. ELIMINAÇÃO: Oferta esgotada. Linha riscada."
        if dem_rest[j] == 0: 
            mask_c[j] = True
            info += "\n4. ELIMINAÇÃO: Demanda atendida. Coluna riscada."
        
        yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info, best_cell, (list(mask_r), list(mask_c)), {"pen_row": pen_r, "pen_col": pen_c})

    custo_total = np.sum(aloc * c)
    info_fim = f"RESOLUÇÃO CONCLUÍDA (VOGEL).\n\nCUSTO TOTAL: {custo_total:.2f}"
    yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info_fim, (-1,-1), (list(mask_r), list(mask_c)), {})

def gen_russell(c, o, d):
    aloc = np.zeros_like(c)
    of_rest, dem_rest = o.copy(), d.copy()
    mask_r = [False] * len(o)
    mask_c = [False] * len(d)
    
    while np.sum(of_rest) > 0 and np.sum(dem_rest) > 0:
        u = [max([c[i,j] for j in range(len(d)) if not mask_c[j]], default=0) if not mask_r[i] else 0 for i in range(len(o))]
        v = [max([c[i,j] for i in range(len(o)) if not mask_r[i]], default=0) if not mask_c[j] else 0 for j in range(len(d))]
        
        deltas = np.full(c.shape, np.inf)
        min_delta = np.inf
        best_cell = (-1, -1)
        
        for i in range(len(o)):
            for j in range(len(d)):
                if not mask_r[i] and not mask_c[j] and aloc[i,j]==0:
                    d_val = c[i,j] - u[i] - v[j]
                    deltas[i,j] = d_val
                    if d_val < min_delta:
                        min_delta = d_val
                        best_cell = (i, j)
        
        info_d = "1. CÁLCULO DOS ÍNDICES Δ (DELTA).\n"
        info_d += "Fórmula: Custo - Maior da Linha - Maior da Coluna."
        yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info_d, (-1,-1), (list(mask_r), list(mask_c)), {"deltas": deltas})

        if best_cell == (-1, -1):
            for i in range(len(o)):
                for j in range(len(d)):
                    if not mask_r[i] and not mask_c[j]:
                        qtd = min(of_rest[i], dem_rest[j])
                        aloc[i,j] = qtd; of_rest[i]-=qtd; dem_rest[j]-=qtd
            break

        i, j = best_cell
        qtd = min(of_rest[i], dem_rest[j])
        aloc[i,j] = qtd
        of_rest[i] -= qtd
        dem_rest[j] -= qtd
        
        info = f"2. SELEÇÃO: Célula ({i+1}, {j+1}) com Delta {min_delta:.1f}.\n"
        info += f"3. ALOCAÇÃO: Alocamos {qtd} (Mínimo entre Oferta e Demanda)."
        
        if of_rest[i] == 0: 
            mask_r[i] = True; info += "\n4. ELIMINAÇÃO: Linha riscada."
        if dem_rest[j] == 0: 
            mask_c[j] = True; info += "\n4. ELIMINAÇÃO: Coluna riscada."
        
        yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info, best_cell, (list(mask_r), list(mask_c)), {"deltas": deltas})

    custo_total = np.sum(aloc * c)
    info_fim = f"RESOLUÇÃO CONCLUÍDA (RUSSELL).\n\nCUSTO TOTAL: {custo_total:.2f}"
    yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info_fim, (-1,-1), (list(mask_r), list(mask_c)), {})

def gen_aleatorio(c, o, d):
    aloc = np.zeros_like(c)
    of_rest, dem_rest = o.copy(), d.copy()
    mask_r = [False] * len(o)
    mask_c = [False] * len(d)
    
    coords = [(i, j) for i in range(len(o)) for j in range(len(d))]
    random.shuffle(coords) 
    
    idx_passo = 0
    while idx_passo < len(coords) and (np.sum(of_rest) > 0):
        i, j = coords[idx_passo]
        
        if of_rest[i] > 0 and dem_rest[j] > 0:
            qtd = min(of_rest[i], dem_rest[j])
            aloc[i, j] = qtd
            of_rest[i] -= qtd
            dem_rest[j] -= qtd
            
            info = f"Sorteio Aleatório: Célula ({i+1}, {j+1}).\nAlocamos {qtd} unidades."
            
            if of_rest[i] == 0: mask_r[i] = True
            if dem_rest[j] == 0: mask_c[j] = True
            
            yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info, (i, j), (list(mask_r), list(mask_c)), {})
        
        idx_passo += 1
        
    custo_total = np.sum(aloc * c)
    info_fim = f"RESOLUÇÃO CONCLUÍDA (ALEATÓRIO).\n\nCUSTO TOTAL: {custo_total:.2f}"
    yield (aloc.copy(), of_rest.copy(), dem_rest.copy(), info_fim, (-1,-1), (list(mask_r), list(mask_c)), {})

# --- OTIMIZAÇÃO (MODI) ---

def encontrar_ciclo(aloc, start_pos):
    r, c = aloc.shape
    path = []
    visited = set()

    def dfs(current, direction): 
        if current == start_pos and len(path) >= 4: return True
        if current in visited and current != start_pos: return False
        
        visited.add(current)
        path.append(current)
        
        i, j = current
        if direction == 0: 
            for nj in range(c):
                if nj != j:
                    if (i, nj) == start_pos or aloc[i, nj] > 0:
                        if dfs((i, nj), 1): return True
        else: 
            for ni in range(r):
                if ni != i:
                    if (ni, j) == start_pos or aloc[ni, j] > 0:
                        if dfs((ni, j), 0): return True
        
        path.pop()
        visited.remove(current)
        return False

    if dfs(start_pos, 0): return path
    path.clear()
    visited.clear()
    if dfs(start_pos, 1): return path
    return None

def gen_otimizacao_modi(custos, alocacao_inicial, oferta, demanda):
    aloc = alocacao_inicial.copy()
    r, c = custos.shape
    
    custo_ini = np.sum(aloc * custos)
    info_start = f"INÍCIO DA OTIMIZAÇÃO\n\nCusto Atual: {custo_ini:.2f}\n"
    info_start += "O algoritmo MODI verificará se é possível reduzir este valor."
    yield (aloc.copy(), oferta, demanda, info_start, (-1,-1), ([],[]), {})
    
    max_iter = 20
    iteracao = 0
    
    while iteracao < max_iter:
        iteracao += 1
        
        # --- TRATAMENTO DE DEGENERESCÊNCIA ---
        num_necessario = r + c - 1
        num_basicas = np.count_nonzero(aloc > 0)
        
        if num_basicas < num_necessario:
            qtd_faltante = num_necessario - num_basicas
            info_deg = f"⚠ DEGENERESCÊNCIA DETECTADA!\n"
            info_deg += f"Temos {num_basicas} alocações, mas precisamos de {num_necessario} (m+n-1).\n"
            info_deg += f"Adicionando {qtd_faltante} Epsilon(s) (ε) para conectar a rede."
            
            adicionados = 0
            empty_cells = []
            for i in range(r):
                for j in range(c):
                    if aloc[i,j] == 0:
                        empty_cells.append(((i,j), custos[i,j]))
            empty_cells.sort(key=lambda x: x[1])
            
            for (i, j), _ in empty_cells:
                if adicionados >= qtd_faltante: break
                
                aloc[i, j] = EPSILON 
                if encontrar_ciclo(aloc, (i, j)):
                    aloc[i, j] = 0 
                else:
                    adicionados += 1
                    info_deg += f"\n• ε adicionado em ({i+1}, {j+1})"
            
            yield (aloc.copy(), oferta, demanda, info_deg, (-1,-1), ([],[]), {})

        # --- CÁLCULO DOS POTENCIAIS ---
        u = [None] * r; v = [None] * c
        u[0] = 0
        
        log_calc = f"ITERAÇÃO {iteracao}: CÁLCULO DOS POTENCIAIS (u, v)\n"
        log_calc += "Fórmula Básica: u[i] + v[j] = Custo[i,j] (para células alocadas)\n"
        log_calc += "1. Definido arbitrariamente: u1 = 0\n"
        
        changed = True
        while changed:
            changed = False
            for i in range(r):
                for j in range(c):
                    if aloc[i, j] > 0: 
                        if u[i] is not None and v[j] is None: 
                            v[j] = custos[i, j] - u[i]
                            log_calc += f"• Célula ({i+1}, {j+1}) [Custo {custos[i,j]}]: "
                            log_calc += f"u{i+1}={u[i]:.0f} → v{j+1} = {custos[i,j]} - {u[i]:.0f} = {v[j]:.0f}\n"
                            changed = True
                        elif u[i] is None and v[j] is not None: 
                            u[i] = custos[i, j] - v[j]
                            log_calc += f"• Célula ({i+1}, {j+1}) [Custo {custos[i,j]}]: "
                            log_calc += f"v{j+1}={v[j]:.0f} → u{i+1} = {custos[i,j]} - {v[j]:.0f} = {u[i]:.0f}\n"
                            changed = True
        
        for i in range(len(u)):
             if u[i] is None: u[i] = 0
        for j in range(len(v)):
             if v[j] is None: v[j] = 0
        
        yield (aloc.copy(), oferta, demanda, log_calc, (-1,-1), ([],[]), {"u":u, "v":v})

        deltas = np.full(custos.shape, np.inf)
        min_delta = 0
        entering_cell = (-1, -1)
        
        for i in range(r):
            for j in range(c):
                if aloc[i, j] == 0: 
                    d_val = custos[i, j] - (u[i] + v[j])
                    deltas[i, j] = d_val
                    if d_val < min_delta - 0.00001: 
                        min_delta = d_val
                        entering_cell = (i, j)
        
        if entering_cell == (-1, -1):
            aloc[aloc == EPSILON] = 0
            custo_final = np.sum(aloc * custos)
            info = f"SOLUÇÃO ÓTIMA ALCANÇADA!\nTodos os custos reduzidos (Cij - ui - vj) são ≥ 0.\n\nCUSTO MÍNIMO FINAL: {custo_final:.2f}"
            yield (aloc.copy(), oferta, demanda, info, (-1,-1), ([],[]), {"deltas": deltas, "final": True})
            break
            
        i_in, j_in = entering_cell
        info_detail = f"ANÁLISE DE CUSTO REDUZIDO:\n"
        info_detail += f"Candidata: Célula ({i_in+1}, {j_in+1}) tem custo reduzido negativo.\n"
        info_detail += f"Delta = {custos[i_in, j_in]} - ({u[i_in]:.0f} + {v[j_in]:.0f}) = {min_delta:.1f}\n"
        info_detail += "Isso indica economia. Iniciando ciclo..."
        
        yield (aloc.copy(), oferta, demanda, info_detail, entering_cell, ([],[]), {"deltas": deltas, "entering": True})
        
        path = encontrar_ciclo(aloc, entering_cell)
        if not path:
            aloc[aloc == EPSILON] = 0
            custo_final = np.sum(aloc * custos)
            info_deg = f"ERRO CRÍTICO: Ciclo não encontrado.\nCusto: {custo_final:.2f}"
            yield (aloc.copy(), oferta, demanda, info_deg, (-1,-1), ([],[]), {})
            break
            
        cells_neg = path[1::2]
        theta = min([aloc[p] for p in cells_neg])
        
        path_grid = np.zeros_like(custos)
        for idx, pos in enumerate(path): 
            path_grid[pos] = 1 if idx % 2 == 0 else -1
            
        info_ciclo = f"CICLO FECHADO:\n"
        info_ciclo += f"Quantidade a mover (Theta): {theta:.2f}\n"
        if theta <= EPSILON:
            info_ciclo += "(Apenas troca de base, valor numérico inalterado)"
        else:
            info_ciclo += "Movendo carga das células (-) para as (+)."

        yield (aloc.copy(), oferta, demanda, info_ciclo, entering_cell, ([],[]), {"path": path_grid})
        
        for idx, pos in enumerate(path):
            if idx % 2 == 0: aloc[pos] += theta
            else: aloc[pos] -= theta
            if abs(aloc[pos]) < 1e-12: aloc[pos] = 0
            
        yield (aloc.copy(), oferta, demanda, "Redistribuição concluída. Recalculando potenciais...", (-1,-1), ([],[]), {})

def get_gerador(metodo, c, o, d):
    if metodo == "Canto Noroeste": return gen_noroeste(c, o, d)
    if metodo == "Custo Mínimo": return gen_minimo(c, o, d)
    if metodo == "Vogel (VAM)": return gen_vogel(c, o, d)
    if metodo == "Russell": return gen_russell(c, o, d)
    if metodo == "Aleatório": return gen_aleatorio(c, o, d)
    return gen_noroeste(c, o, d)

def resolver_canto_noroeste(c, o, d):
    g = gen_noroeste(c, o, d); last=None; 
    for p in g: last=p
    return last[0], np.sum(last[0]*c)
def resolver_custo_minimo(c, o, d):
    g = gen_minimo(c, o, d); last=None; 
    for p in g: last=p
    return last[0], np.sum(last[0]*c)
def resolver_vogel(c, o, d):
    g = gen_vogel(c, o, d); last=None; 
    for p in g: last=p
    return last[0], np.sum(last[0]*c)
def resolver_russell(c, o, d):
    g = gen_russell(c, o, d); last=None; 
    for p in g: last=p
    return last[0], np.sum(last[0]*c)
def resolver_aleatorio(c, o, d):
    g = gen_aleatorio(c, o, d); last=None; 
    for p in g: last=p
    return last[0], np.sum(last[0]*c)
def resolver_otimo_modi(c, o, d):
    aloc, _ = resolver_vogel(c, o, d)
    g = gen_otimizacao_modi(c, aloc, o, d); last=None; 
    for p in g: last=p
    return last[0], np.sum(last[0]*c)