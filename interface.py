import customtkinter as ctk
from tkinter import messagebox
import numpy as np
from PIL import Image
import os
import sys
import logica

# --- CONFIGURAÇÃO VISUAL ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")
COR_BG = "#242424"
COR_CARD = "#333333"
COR_AZUL = "#1F6AA5"
COR_VERDE = "#2CC985"
COR_AMARELO = "#F2A33C"
COR_VERMELHO = "#D35B58"

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def formatar_numero(valor):
    if valor == float("inf"): return "∞"
    if valor == int(valor): return str(int(valor))
    return f"{valor:.2f}".rstrip("0").rstrip(".")

# =============================================================================
# CONTEÚDO TEÓRICO 
# =============================================================================
CONTEUDO_TEORICO = {
    "problema": {
        "titulo": "1. O Problema do Transporte",
        "blocos": [
            ("Conceito Logístico", "O Problema do Transporte (PT) trata do planejamento da distribuição de bens de diversas fontes (Fábricas/Origens) para diversos destinos (Lojas/Consumidores). O desafio não é apenas entregar, mas decidir 'quem envia para quem'."),
            ("O Objetivo (Função Z)", "O objetivo matemático é MINIMIZAR o Custo Total de frete (Z). Queremos a combinação de rotas mais barata possível que atenda toda a demanda das lojas sem exceder a capacidade das fábricas."),
            ("Estrutura da Matriz", "O problema é modelado em uma tabela onde:\n• Linhas: Representam as Origens e sua Oferta (S).\n• Colunas: Representam os Destinos e sua Demanda (D).\n• Células: Contêm o Custo Unitário (Cij) de cada rota."),
            ("Fórmula", "Minimizar Z = ∑ (Custo Unitário × Quantidade Transportada)")
        ]
    },
    "balanceamento": {
        "titulo": "2. Balanceamento de Oferta e Demanda",
        "blocos": [
            ("O Princípio do Equilíbrio", "Para que os algoritmos de transporte funcionem matematicamente, o sistema precisa estar fechado: a soma total da Oferta deve ser exatamente igual à soma total da Demanda (∑Sᵢ = ∑Dⱼ)."),
            ("O que fazer se não for igual?", "Na prática, raramente são iguais. Se a Oferta > Demanda, cria-se um 'Destino Fictício' para absorver a sobra. Se a Demanda > Oferta, cria-se uma 'Origem Fictícia'."),
            ("Custo Zero", "Esses nós fictícios têm Custo de Transporte = 0, pois representam mercadorias que não foram enviadas (estoque) ou demandas não atendidas, sem custo de frete real.")
        ]
    },
    "heuristica": {
        "titulo": "3. Soluções Iniciais (Heurísticas)",
        "blocos": [
            ("Por que usar Heurísticas?", "Problemas de transporte reais podem ter milhares de rotas. Calcular a solução exata desde o início é computacionalmente custoso (problema NP-Difícil) devido à explosão combinatória de possibilidades."),
            ("Eficiência vs. Eficácia", "Heurísticas são métodos práticos que encontram uma Solução Viável em tempo recorde. Heurísticas básicas (como Canto Noroeste) são rápidas mas geram custos altos. Heurísticas avançadas (como Vogel) gastam mais tempo analisando penalidades, mas geram custos muito menores.")
        ]
    },
    "otimizacao": {
        "titulo": "4. Otimização e Otimalidade",
        "blocos": [
            ("A Pergunta Chave", "Uma vez que temos uma solução inicial, precisamos perguntar: 'É possível gastar menos?'. A Otimização é o processo de ajustar as rotas sucessivamente até garantir que não há mais economia possível."),
            ("Teoria da Dualidade", "Para testar a otimalidade, associamos um valor econômico implícito a cada localidade, chamados de Potenciais ou Multiplicadores (u para linhas, v para colunas)."),
            ("A Regra Fundamental", "Para qualquer rota que esteja sendo usada (alocada), a soma dos potenciais da origem e do destino deve ser igual ao custo real do frete:\n\nu + v = Custo Real\n\nIsso cria um sistema de referência para avaliarmos se as outras rotas (vazias) valem a pena.")
        ]
    },
    "modi": {
        "titulo": "5. Algoritmo MODI e Degenerescência",
        "blocos": [
            ("Passo 1: Verificação de Degenerescência", "Antes de calcular, verificamos a regra: Nº de Alocações = Linhas + Colunas - 1. Se houver menos alocações do que isso, a solução é DEGENERADA. Isso 'quebra' a rede e impede o cálculo dos potenciais."),
            ("Passo 2: O Método Epsilon (ε)", "Se houver degenerescência, aplicamos o Artifício Epsilon. Inserimos uma quantidade fictícia infinitesimal (ε ≈ 0) em uma célula vazia estratégica. Isso reconecta a matemática da rede sem alterar o Custo Total."),
            ("Passo 3: Mapear Potenciais", "Com a rede ajustada, calculamos u e v usando as rotas ativas (ou ε): u + v = Custo Real."),
            ("Passo 4: Teste de Otimalidade", "Para as rotas vazias, calculamos o Índice Delta: Delta = Custo - (u + v). Se Delta < 0, a rota é vantajosa."),
            ("Passo 5: Ciclo (Stepping-Stone)", "Se houver melhoria, criamos um ciclo fechado (+ - + -) para redistribuir a carga para a nova rota.")
        ]
    }
}

# =============================================================================
# TEXTOS DOS MÉTODOS 
# =============================================================================
TEXTOS_METODOS = {
    "noroeste": {
        "titulo": "Canto Noroeste",
        "conceito": "É o método mais simples e direto. Ele ignora completamente os valores dos custos de transporte, priorizando apenas o preenchimento da matriz de forma sequencial e organizada.",
        "algoritmo": "1. Inicie a alocação na célula superior esquerda (Canto Noroeste).\n2. Atribua o máximo possível (mínimo entre oferta e demanda).\n3. Se a oferta da linha acabar, mova-se para baixo.\n4. Se a demanda da coluna acabar, mova-se para a direita.\n5. Repita até atender todas as demandas."
    },
    "minimo": {
        "titulo": "Custo Mínimo",
        "conceito": "Método guloso (Greedy). Busca a economia imediata, priorizando as rotas mais baratas disponíveis em toda a matriz, sem considerar consequências futuras.",
        "algoritmo": "1. Identifique a célula com o menor custo unitário em toda a matriz não riscada.\n2. Aloque o máximo possível nela.\n3. Ajuste a oferta e demanda restantes.\n4. Risque a linha ou coluna que foi satisfeita.\n5. Repita o processo até o fim."
    },
    "vogel": {
        "titulo": "Aproximação de Vogel (VAM)",
        "conceito": "Método avançado que introduz o conceito de 'Penalidade' ou Custo de Oportunidade. Ele evita tomar decisões que obriguem o uso de rotas muito caras posteriormente.",
        "algoritmo": "1. Para cada linha e coluna, calcule a penalidade (diferença entre os dois menores custos).\n2. Identifique a linha ou coluna com a MAIOR penalidade.\n3. Nessa fila escolhida, aloque o máximo possível na célula de menor custo.\n4. Recalcule as penalidades e repita."
    },
    "russell": {
        "titulo": "Método de Russell",
        "conceito": "Método comparativo. Ele não olha apenas se o custo é baixo, mas se ele é baixo em comparação com as piores opções (maiores custos) daquela linha e coluna.",
        "algoritmo": "1. Para cada linha i e coluna j, identifique o maior custo restante (U e V).\n2. Calcule o índice Delta para cada célula vazia: Delta = Custo - U - V.\n3. Selecione a célula com o Delta mais negativo.\n4. Aloque o máximo possível nela (Mínimo entre oferta e demanda) e repita."
    },
    "aleatorio": {
        "titulo": "Aleatório",
        "conceito": "Método estocástico utilizado apenas para fins de comparação acadêmica. Demonstra que a falta de critério leva a custos elevados.",
        "algoritmo": "1. Liste todas as células disponíveis.\n2. Sorteie uma célula aleatoriamente.\n3. Aloque o máximo possível.\n4. Repita até satisfazer as restrições."
    }
}

# =============================================================================
# TELA DE ANIMAÇÃO
# =============================================================================
class TelaAnimacao(ctk.CTkFrame):
    def __init__(self, master, app_controller, custos, oferta, demanda, passos_resolucao, metodo_nome, callback_voltar, gerador_otimizacao=None):
        super().__init__(master, fg_color=COR_BG)
        self.app = app_controller
        self.callback_voltar = callback_voltar
        
        self.custos = custos
        self.oferta_orig = oferta
        self.demanda_orig = demanda
        self.passos = list(passos_resolucao) 
        self.gerador_otimizacao = list(gerador_otimizacao) if gerador_otimizacao else None
        self.idx = 0
        self.metodo_nome = metodo_nome
        self.fase_atual = 1
        
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        top = ctk.CTkFrame(self, fg_color=COR_CARD, height=80)
        top.grid(row=0, column=0, columnspan=2, sticky="ew", padx=0, pady=(0, 10))
        
        ctk.CTkButton(top, text="⬅ Voltar", width=120, font=("Roboto", 16), fg_color="transparent", border_width=1, command=self.callback_voltar).pack(side="left", padx=30, pady=20)
        self.lbl_titulo = ctk.CTkLabel(top, text=f"Execução: {metodo_nome}", font=("Roboto", 24, "bold"))
        self.lbl_titulo.pack(side="left")

        self.frm_mat = ctk.CTkScrollableFrame(self, label_text="Tableau", label_font=("Roboto", 16, "bold"), fg_color=COR_CARD)
        self.frm_mat.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        
        self.frm_inf = ctk.CTkFrame(self, fg_color=COR_CARD)
        self.frm_inf.grid(row=1, column=1, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(self.frm_inf, text="Análise Detalhada", font=("Roboto", 20, "bold")).pack(pady=20)
        self.txt = ctk.CTkTextbox(self.frm_inf, font=("Roboto", 16), height=300, wrap="word", fg_color="#2b2b2b")
        self.txt.pack(fill="x", padx=15)
        
        self.ctrls = ctk.CTkFrame(self.frm_inf, fg_color="transparent")
        self.ctrls.pack(side="bottom", pady=20, fill="x")
        
        self.btn_prev = ctk.CTkButton(self.ctrls, text="◀ ANTERIOR", font=("Roboto", 16), height=50, fg_color=COR_AZUL, command=self.prev)
        self.btn_prev.pack(side="left", padx=10, expand=True)
        
        self.btn_next = ctk.CTkButton(self.ctrls, text="PRÓXIMO ▶", font=("Roboto", 16), height=50, fg_color=COR_VERDE, command=self.next)
        
        self.btn_transicao = ctk.CTkButton(self.ctrls, text="INICIAR OTIMIZAÇÃO (MODI) 🚀", font=("Roboto", 16, "bold"), height=50, fg_color="purple", command=self.avancar_para_otimizacao)
        
        self.btn_fim = ctk.CTkButton(self.ctrls, text="✅ FIM", fg_color="gray", state="disabled", height=50)

        self.update_view()

    def next(self):
        if self.idx < len(self.passos)-1:
            self.idx += 1
            self.update_view()

    def prev(self):
        if self.idx > 0:
            self.idx -= 1
            self.update_view()

    def avancar_para_otimizacao(self):
        self.passos.extend(self.gerador_otimizacao)
        self.idx += 1
        self.fase_atual = 2
        self.gerador_otimizacao = None
        self.lbl_titulo.configure(text=f"Otimização: {self.metodo_nome} -> MODI")
        self.btn_transicao.pack_forget()
        self.btn_next.pack(side="right", padx=10, expand=True)
        self.update_view()

    def update_view(self):
        dados = self.passos[self.idx]
        self.txt.configure(state="normal")
        self.txt.delete("0.0", "end")
        self.txt.insert("0.0", dados[3])
        self.txt.configure(state="disabled")
        
        self.render(dados[0], dados[1], dados[2], dados[4], dados[5][0], dados[5][1], dados[6])
        
        self.btn_prev.configure(state="normal" if self.idx > 0 else "disabled")
        self.btn_next.pack_forget()
        self.btn_transicao.pack_forget()
        self.btn_fim.pack_forget()
        
        if self.idx == len(self.passos)-1:
            if self.gerador_otimizacao and self.fase_atual == 1:
                self.btn_transicao.pack(side="right", padx=10, expand=True)
            else:
                txt = "✅ FIM"
                self.btn_fim.configure(text=txt)
                self.btn_fim.pack(side="right", padx=10, expand=True)
        else:
            self.btn_next.configure(text="PRÓXIMO ▶", fg_color=COR_VERDE, state="normal")
            self.btn_next.pack(side="right", padx=10, expand=True)

    def render(self, aloc, of, dem, foco, rl, rc, info):
        for w in self.frm_mat.winfo_children():
            w.destroy()
        
        container = ctk.CTkFrame(self.frm_mat, fg_color="transparent")
        container.pack(expand=True, fill="both", pady=20)
        inner = ctk.CTkFrame(container, fg_color="transparent")
        inner.pack(anchor="center")
        
        r, c = self.custos.shape
        
        for j in range(c): 
            ctk.CTkLabel(inner, text=f"D{j+1}", font=("bold",14)).grid(row=0, column=j+1, padx=5, pady=5)
        ctk.CTkLabel(inner, text="OFERTA", font=("bold",14), text_color=COR_AMARELO).grid(row=0, column=c+1, padx=5)
        
        if "pen_row" in info:
            ctk.CTkLabel(inner, text="PENAL", font=("bold",14), text_color=COR_VERMELHO).grid(row=0, column=c+2, padx=5)
        
        if "v" in info:
            for j in range(c):
                val = info["v"][j]
                t = str(val) if val!=0 else "0"
                ctk.CTkLabel(inner, text=f"v={t}", font=("Arial",12), text_color="cyan").grid(row=r+2, column=j+1)

        for i in range(r):
            ctk.CTkLabel(inner, text=f"O{i+1}", font=("bold",14)).grid(row=i+1, column=0, padx=5)
            
            if "pen_row" in info:
                val = info["pen_row"][i]
                t = str(val) if val != -1 else "-"
                ctk.CTkLabel(inner, text=t, font=("Arial",14), text_color=COR_VERMELHO).grid(row=i+1, column=c+2)

            if "u" in info:
                val = info["u"][i]
                t = str(val) if val!=0 else "0"
                ctk.CTkLabel(inner, text=f"u={t}", font=("Arial",12), text_color="cyan").grid(row=i+1, column=c+2)

            for j in range(c):
                bg = "#404040"
                border = "#555"
                txt_col = "#aaaaaa"
                
                if rl and rl[i]:
                    bg = "#252525"
                    border = "#333"
                if rc and rc[j]:
                    bg = "#252525"
                    border = "#333"
                
                if "path" in info and info["path"][i,j] != 0:
                    bg = "#2b5c2b" if info["path"][i,j] == 1 else "#5c2b2b"
                    txt_col = "white"
                elif (i,j)==foco:
                    bg = COR_AMARELO
                    txt_col = "black"
                elif aloc[i,j]>0:
                    bg = COR_AZUL
                    txt_col = "white"
                
                f = ctk.CTkFrame(inner, width=70, height=70, fg_color=bg, border_width=1, border_color=border)
                f.grid(row=i+1, column=j+1, padx=3, pady=3)
                f.pack_propagate(False)
                
                ctk.CTkLabel(f, text=formatar_numero(self.custos[i,j]), font=("Arial", 14, "bold"), text_color=txt_col).place(relx=0.85, rely=0.1, anchor="ne")
                
                ct, cc = "", "white"
                if aloc[i,j]>0: 
                    ct = formatar_numero(aloc[i,j])
                elif "deltas" in info and info["deltas"][i,j]!=np.inf:
                    val_d = info['deltas'][i,j]
                    ct = f"Δ{val_d:.0f}"
                    cc = "#ff5555" if val_d < 0 else "#aaaaaa"
                
                if ct: 
                    ctk.CTkLabel(f, text=ct, font=("Arial",18,"bold"), text_color=cc).place(relx=0.5, rely=0.6, anchor="center")
            
            ctk.CTkLabel(inner, text=formatar_numero(of[i]), font=("Arial",14), text_color=COR_AMARELO).grid(row=i+1, column=c+1)
        
        ctk.CTkLabel(inner, text="DEMANDA", font=("bold",14), text_color=COR_AMARELO).grid(row=r+1, column=0)
        for j in range(c): 
            ctk.CTkLabel(inner, text=formatar_numero(dem[j]), font=("Arial",14), text_color=COR_AMARELO).grid(row=r+1, column=j+1)
        
        if "pen_col" in info:
            ctk.CTkLabel(inner, text="PENAL", font=("bold",14), text_color=COR_VERMELHO).grid(row=r+2, column=0)
            for j in range(c):
                val = info["pen_col"][j]
                t = str(val) if val != -1 else "-"
                ctk.CTkLabel(inner, text=t, font=("Arial",14), text_color=COR_VERMELHO).grid(row=r+2, column=j+1)

# =============================================================================
# TELA MENU TUTORIAL 
# =============================================================================
class TelaMenuTutorial(ctk.CTkFrame):
    def __init__(self, master, app_controller):
        super().__init__(master, fg_color=COR_BG)
        self.app = app_controller
        ctk.CTkLabel(self, text="📚 Central de Aprendizado", font=("Roboto", 32, "bold"), text_color="white").pack(pady=(50, 10))
        ctk.CTkLabel(self, text="Escolha uma trilha de conhecimento", font=("Roboto", 18), text_color="gray").pack(pady=(0, 50))
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack()
        ctk.CTkButton(grid, text="FUNDAMENTOS\nTEÓRICOS\n(Sobre)", width=300, height=150, 
                      fg_color=COR_CARD, hover_color="#444", font=("bold", 20),
                      command=self.app.abrir_teoria).grid(row=0, column=0, padx=20)
        ctk.CTkButton(grid, text="MÉTODOS DE\nRESOLUÇÃO\n(Algoritmos)", width=300, height=150, 
                      fg_color=COR_CARD, hover_color="#444", font=("bold", 20),
                      command=self.app.abrir_metodos).grid(row=0, column=1, padx=20)
        ctk.CTkButton(self, text="⬅ Voltar ao Menu Principal", width=250, height=50, 
                      fg_color="transparent", border_width=1, command=self.app.abrir_menu).pack(pady=50)

# =============================================================================
# TELA: TEORIA 
# =============================================================================
class TelaTeoria(ctk.CTkFrame):
    def __init__(self, master, app_controller, pagina_inicial=None):
        super().__init__(master, fg_color=COR_BG)
        self.app = app_controller
        
        self.paginas = {
            'problema': self.pg_generica,
            'balanceamento': self.pg_generica,
            'heuristica': self.pg_generica,
            'otimizacao': self.pg_generica,
            'modi': self.pg_generica
        }
        self.pagina_atual_key = pagina_inicial if pagina_inicial in self.paginas else 'problema'
        
        top = ctk.CTkFrame(self, fg_color=COR_CARD, height=80)
        top.pack(fill="x")
        ctk.CTkButton(top, text="⬅ Voltar", width=150, font=("Roboto", 16), fg_color="transparent", border_width=1, command=self.app.abrir_hub).pack(side="left", padx=30, pady=20)
        ctk.CTkLabel(top, text="Fundamentos Teóricos", font=("Roboto", 26, "bold")).pack(side="left")
        cont = ctk.CTkFrame(self, fg_color="transparent")
        cont.pack(fill="both", expand=True, padx=20, pady=20)
        menu = ctk.CTkFrame(cont, width=250, fg_color=COR_CARD)
        menu.pack(side="left", fill="y", padx=(0, 20))
        ctk.CTkLabel(menu, text="TÓPICOS", font=("bold", 16), text_color="gray").pack(pady=(20, 10))
        
        bts = [("O Problema", 'problema'), 
               ("Balanceamento", 'balanceamento'), 
               ("Heurísticas", 'heuristica'), 
               ("Otimização", 'otimizacao'), 
               ("Algoritmo MODI", 'modi')]
               
        for n, k in bts: 
            ctk.CTkButton(menu, text=n, font=("Roboto", 16), fg_color="transparent", hover_color="#444", anchor="w", 
                          command=lambda key=k: self.mudar_pagina(key)).pack(fill="x", pady=5, padx=10)

        self.conteudo = ctk.CTkScrollableFrame(cont, fg_color=COR_CARD)
        self.conteudo.pack(side="right", fill="both", expand=True)
        self.mudar_pagina(self.pagina_atual_key)

    def mudar_pagina(self, key):
        self.pagina_atual_key = key
        self.paginas[key](key)

    def limpar(self):
        for w in self.conteudo.winfo_children():
            w.destroy()

    def titulo(self, t): 
        ctk.CTkLabel(self.conteudo, text=t, font=("Roboto",32,"bold"), text_color="white").pack(pady=30, anchor="center")
    def subtitulo(self, t): 
        ctk.CTkLabel(self.conteudo, text=t, font=("Roboto",24,"bold"), text_color=COR_AMARELO).pack(pady=(20,10), anchor="center")
    def texto(self, t): 
        ctk.CTkLabel(self.conteudo, text=t, font=("Roboto",18), text_color="#d0d0d0", justify="center", wraplength=750).pack(pady=5, padx=30, anchor="center")
    def img(self, n):
        try:
            p = resource_path(n)
            if os.path.exists(p):
                pil_img = Image.open(p)
                im = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(600, 350))
                ctk.CTkLabel(self.conteudo, text="", image=im).pack(pady=30, anchor="center")
        except: 
            pass

    def pg_generica(self, key):
        self.limpar()
        dado = CONTEUDO_TEORICO[key]
        self.titulo(dado["titulo"])
        
        nome_arquivo = "img_intro.png" if key == "problema" else f"img_{key}.png"
        self.img(nome_arquivo)
        
        for subtitulo, texto in dado["blocos"]:
            self.subtitulo(subtitulo)
            self.texto(texto)

# =============================================================================
# TELA: MÉTODOS DE RESOLUÇÃO 
# =============================================================================
class TelaMetodos(ctk.CTkFrame):
    def __init__(self, master, app_controller, pagina_inicial=None):
        super().__init__(master, fg_color=COR_BG)
        self.app = app_controller
        self.pagina_atual_key = pagina_inicial if pagina_inicial else 'noroeste'
        
        top = ctk.CTkFrame(self, fg_color=COR_CARD, height=80)
        top.pack(fill="x")
        ctk.CTkButton(top, text="⬅ Voltar", width=150, font=("Roboto", 16), fg_color="transparent", border_width=1, command=self.app.abrir_hub).pack(side="left", padx=30, pady=20)
        ctk.CTkLabel(top, text="Métodos de Resolução", font=("Roboto", 26, "bold")).pack(side="left")
        cont = ctk.CTkFrame(self, fg_color="transparent")
        cont.pack(fill="both", expand=True, padx=20, pady=20)
        menu = ctk.CTkFrame(cont, width=250, fg_color=COR_CARD)
        menu.pack(side="left", fill="y", padx=(0, 20))
        ctk.CTkLabel(menu, text="ALGORITMOS", font=("bold", 16), text_color="gray").pack(pady=(20, 10))
        
        bts = [("Canto Noroeste", 'noroeste'), 
               ("Custo Mínimo", 'minimo'), 
               ("Vogel (VAM)", 'vogel'), 
               ("Russell", 'russell'), 
               ("Aleatório", 'aleatorio')]
               
        for n, key in bts: 
            ctk.CTkButton(menu, text=n, font=("Roboto", 16), fg_color="transparent", hover_color="#444", anchor="w", 
                          command=lambda k=key: self.mudar_pagina(k)).pack(fill="x", pady=5, padx=10)

        self.conteudo = ctk.CTkScrollableFrame(cont, fg_color=COR_CARD)
        self.conteudo.pack(side="right", fill="both", expand=True)
        self.mudar_pagina(self.pagina_atual_key)
    
    def mudar_pagina(self, key):
        self.pagina_atual_key = key
        self.limpar()
        dado = TEXTOS_METODOS[key]
        self.titulo(dado["titulo"])
        self.img(f"img_{key}.png")
        self.subtitulo("O Conceito")
        self.texto(dado["conceito"])
        self.subtitulo("O Algoritmo")
        self.texto(dado["algoritmo"])
        self.btn_sim(dado["titulo"])

    def limpar(self):
        for w in self.conteudo.winfo_children():
            w.destroy()

    def titulo(self, t): 
        ctk.CTkLabel(self.conteudo, text=t, font=("Roboto",32,"bold"), text_color="white").pack(pady=30, anchor="center")
    def subtitulo(self, t): 
        ctk.CTkLabel(self.conteudo, text=t, font=("Roboto",24,"bold"), text_color=COR_AMARELO).pack(pady=(20,10), anchor="center")
    def texto(self, t): 
        ctk.CTkLabel(self.conteudo, text=t, font=("Roboto",18), text_color="#d0d0d0", justify="center", wraplength=750).pack(pady=5, padx=30, anchor="center")
    def img(self, n):
        try:
            p = resource_path(n)
            if os.path.exists(p):
                pil_img = Image.open(p)
                im = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(600, 350))
                ctk.CTkLabel(self.conteudo, text="", image=im).pack(pady=30, anchor="center")
        except: 
            pass
    
    def voltar_para_metodo(self):
        self.app.trocar_tela(lambda p, c: TelaMetodos(p, c, pagina_inicial=self.pagina_atual_key))

    def btn_sim(self, met_titulo): 
        def acao():
            mapa_nomes = {
                "Canto Noroeste": "Canto Noroeste",
                "Custo Mínimo": "Custo Mínimo",
                "Aproximação de Vogel (VAM)": "Vogel (VAM)", 
                "Método de Russell": "Russell",             
                "Aleatório": "Aleatório"
            }
            met_chave = mapa_nomes.get(met_titulo, "Canto Noroeste") 

            c=np.array([[100, 10, 20, 15], [80, 90, 10, 5], [5, 60, 40, 30]])
            o=np.array([30, 40, 30])
            d=np.array([20, 20, 30, 30])
            
            gen_heuristica = logica.get_gerador(met_chave, c, o, d)
            passos_heuristica = list(gen_heuristica)
            self.app.trocar_tela(lambda parent, controller: TelaAnimacao(
                parent, controller, c, o, d, 
                passos_heuristica, met_titulo,
                self.voltar_para_metodo, 
                gerador_otimizacao=None
            ))
        ctk.CTkButton(self.conteudo, text=f"▶ SIMULAR {met_titulo.upper()}", fg_color=COR_AMARELO, height=60, font=("Bold",16), command=acao).pack(pady=40, anchor="center")

# =============================================================================
# TELA SOLVER
# =============================================================================
class TelaSolver(ctk.CTkFrame):
    def __init__(self, master, app_controller):
        super().__init__(master, fg_color=COR_BG)
        self.app = app_controller
        
        top = ctk.CTkFrame(self, fg_color=COR_CARD, height=80)
        top.pack(fill="x")
        ctk.CTkButton(top, text="⬅ Menu Principal", width=150, font=("Roboto", 16), fg_color="transparent", border_width=1, command=self.app.abrir_menu).pack(side="left", padx=30, pady=20)
        ctk.CTkLabel(top, text="🔧 Laboratório Solver", font=("Roboto", 26, "bold")).pack(side="left")
        
        cont = ctk.CTkFrame(self, fg_color="transparent")
        cont.pack(fill="both", expand=True, padx=20, pady=20)
        
        conf = ctk.CTkFrame(cont, fg_color=COR_CARD)
        conf.pack(fill="x", pady=(0, 20))
        ctk.CTkLabel(conf, text="Origens x Destinos:", font=("Roboto", 16)).pack(side="left", padx=15)
        self.eo = ctk.CTkEntry(conf, width=40, font=("Roboto", 16))
        self.eo.pack(side="left")
        self.ed = ctk.CTkEntry(conf, width=40, font=("Roboto", 16))
        self.ed.pack(side="left", padx=5)
        ctk.CTkButton(conf, text="Gerar Grade", font=("Roboto", 16), fg_color=COR_AZUL, command=self.gerar).pack(side="left", padx=15)
        ctk.CTkButton(conf, text="Carregar Exemplo", font=("Roboto", 16), fg_color="purple", command=self.exemplo).pack(side="left", padx=15)
        ctk.CTkButton(conf, text="🗑️ Limpar", font=("Roboto", 16), fg_color="#555", hover_color="#333", width=80, command=self.resetar).pack(side="right", padx=15)

        self.scroll = ctk.CTkScrollableFrame(cont, label_text="Matriz de Custos", label_font=("Roboto", 16, "bold"), fg_color=COR_CARD)
        self.scroll.pack(fill="both", expand=True)

        acts = ctk.CTkFrame(self, fg_color=COR_CARD, height=100)
        acts.pack(fill="x", side="bottom")
        ctk.CTkLabel(acts, text="Método:", font=("Roboto", 18)).pack(side="left", padx=20)
        self.met = ctk.CTkOptionMenu(acts, font=("Roboto", 16), values=["Canto Noroeste", "Custo Mínimo", "Vogel (VAM)", "Russell", "Aleatório"])
        self.met.pack(side="left")
        
        ctk.CTkButton(acts, text="COMPARAR TODOS", font=("Roboto", 16, "bold"), fg_color=COR_VERMELHO, height=50, command=self.comparar).pack(side="right", padx=20)
        
        ctk.CTkButton(acts, text="OTIMIZAR (MODI)", font=("Roboto", 16, "bold"), fg_color="purple", height=50, command=self.otimizar).pack(side="right", padx=10)
        
        ctk.CTkButton(acts, text="PASSO A PASSO", font=("Roboto", 16, "bold"), fg_color=COR_AMARELO, height=50, command=self.animar).pack(side="right", padx=10)
        ctk.CTkButton(acts, text="RESOLVER", font=("Roboto", 16, "bold"), fg_color=COR_VERDE, height=50, command=self.resolver).pack(side="right", padx=10)
        
        self.mat_ents, self.off_ents, self.dem_ents = [], [], []
        
        if self.app.cache_solver:
            self.restaurar_estado(self.app.cache_solver)
        else:
            self.eo.insert(0,"3")
            self.ed.insert(0,"4")
            self.gerar()

    def salvar_estado(self):
        try:
            self.app.cache_solver = {
                'rows': self.eo.get(),
                'cols': self.ed.get(),
                'matriz': [[e.get() for e in l] for l in self.mat_ents],
                'oferta': [e.get() for e in self.off_ents],
                'demanda': [e.get() for e in self.dem_ents],
                'metodo': self.met.get()
            }
        except:
            pass

    def restaurar_estado(self, dados):
        self.eo.insert(0, dados['rows'])
        self.ed.insert(0, dados['cols'])
        self.gerar()
        
        for i, l in enumerate(dados['matriz']):
            for j, v in enumerate(l): 
                if i < len(self.mat_ents) and j < len(self.mat_ents[i]):
                    self.mat_ents[i][j].insert(0, v)
        for i, v in enumerate(dados['oferta']): 
            if i < len(self.off_ents):
                self.off_ents[i].insert(0, v)
        for j, v in enumerate(dados['demanda']): 
            if j < len(self.dem_ents):
                self.dem_ents[j].insert(0, v)
        
        if 'metodo' in dados:
            self.met.set(dados['metodo'])

    def resetar(self):
        self.app.cache_solver = None
        self.eo.delete(0, "end")
        self.eo.insert(0, "3")
        self.ed.delete(0, "end")
        self.ed.insert(0, "4")
        self.gerar()

    def voltar(self):
        self.salvar_estado()
        self.app.abrir_menu()

    def gerar(self):
        try:
            r = int(self.eo.get())
            c = int(self.ed.get())
            if r > 15 or c > 15:
                messagebox.showwarning("Aviso", "Max 15x15.")
                return
        except:
            return

        for w in self.scroll.winfo_children():
            w.destroy()
        
        self.mat_ents, self.off_ents, self.dem_ents = [], [], []
        
        container = ctk.CTkFrame(self.scroll, fg_color="transparent")
        container.pack(expand=True, fill="both", pady=10)
        inner = ctk.CTkFrame(container, fg_color="transparent")
        inner.pack(anchor="center")
        
        for j in range(c):
            ctk.CTkLabel(inner, text=f"D{j+1}", font=("bold",14)).grid(row=0, column=j+1, padx=5)
        ctk.CTkLabel(inner, text="OFERTA", font=("bold",14), text_color=COR_AMARELO).grid(row=0, column=c+1)
        for i in range(r):
            ctk.CTkLabel(inner, text=f"O{i+1}", font=("bold",14)).grid(row=i+1, column=0, padx=5)
            l=[]
            for j in range(c):
                e=ctk.CTkEntry(inner, width=60, font=("Roboto",14))
                e.grid(row=i+1, column=j+1, padx=2, pady=2)
                l.append(e)
            self.mat_ents.append(l)
            oe=ctk.CTkEntry(inner, width=70, font=("Roboto",14))
            oe.grid(row=i+1, column=c+1, padx=10)
            self.off_ents.append(oe)
        ctk.CTkLabel(inner, text="DEMANDA", font=("bold",14), text_color=COR_AMARELO).grid(row=r+1, column=0)
        for j in range(c):
            de=ctk.CTkEntry(inner, width=60, font=("Roboto",14))
            de.grid(row=r+1, column=j+1, padx=2, pady=10)
            self.dem_ents.append(de)

    def coletar(self):
        try:
            c = [[float(e.get()) for e in l] for l in self.mat_ents]
            o = [float(e.get()) for e in self.off_ents]
            d = [float(e.get()) for e in self.dem_ents]
            return logica.balancear_problema(c, o, d)
        except ValueError:
            messagebox.showerror("Erro de Preenchimento", "Certifique-se de que TODOS os campos estão preenchidos e contêm apenas números.")
            return None

    def exemplo(self):
        self.resetar()
        self.eo.delete(0,"end")
        self.eo.insert(0,"3")
        self.ed.delete(0,"end")
        self.ed.insert(0,"4")
        self.gerar()
        
        # MATRIZ DIDÁTICA
        dc=[[100, 10, 20, 15], [80, 90, 10, 5], [5, 60, 40, 30]]
        do=[30, 40, 30]
        dd=[20, 20, 30, 30]
        
        for i,r in enumerate(dc):
            for j,v in enumerate(r):
                self.mat_ents[i][j].insert(0,str(v))
            self.off_ents[i].insert(0,str(do[i]))
        for j,v in enumerate(dd):
            self.dem_ents[j].insert(0,str(v))

    def resolver(self):
        self.salvar_estado()
        d = self.coletar()
        if d:
            m = self.met.get()
            if m=="Canto Noroeste": _, c = logica.resolver_canto_noroeste(*d)
            elif m=="Custo Mínimo": _, c = logica.resolver_custo_minimo(*d)
            elif m=="Aleatório": _, c = logica.resolver_aleatorio(*d)
            else: _, c = logica.resolver_vogel(*d)
            messagebox.showinfo("Resultado (Resolução Inicial)", f"Custo: {c:.2f}")

    def animar(self):
        self.salvar_estado()
        d = self.coletar()
        m = self.met.get()
        if d:
            gen_heuristica = logica.get_gerador(m, *d)
            passos_heuristica = list(gen_heuristica)
            self.app.trocar_tela(lambda p, c: TelaAnimacao(p, c, *d, passos_heuristica, m, self.app.abrir_solver, gerador_otimizacao=None))
    
    def otimizar(self):
        self.salvar_estado()
        data = self.coletar()
        if not data: return
        custos, oferta, demanda = data
        metodo = self.met.get()
        
        gen_heuristica = logica.get_gerador(metodo, custos, oferta, demanda)
        passos_heuristica = list(gen_heuristica)
        aloc_final = passos_heuristica[-1][0]
        
        gen_modi = logica.gen_otimizacao_modi(custos, aloc_final, oferta, demanda)
        
        self.app.trocar_tela(lambda p, c: TelaAnimacao(p, c, custos, oferta, demanda, passos_heuristica, metodo, self.app.abrir_solver, gerador_otimizacao=gen_modi))

    def comparar(self):
        self.salvar_estado()
        d = self.coletar()
        if d:
            res = [("Aleatório", logica.resolver_aleatorio(*d)[1]),
                   ("Noroeste", logica.resolver_canto_noroeste(*d)[1]),
                   ("Mínimo", logica.resolver_custo_minimo(*d)[1]),
                   ("Vogel", logica.resolver_vogel(*d)[1]),
                   ("Russell", logica.resolver_russell(*d)[1])]
            res.sort(key=lambda x: x[1])
            
            try:
                _, custo_otimo = logica.resolver_otimo_modi(*d)
                txt_otimo = f"\n━━━━━━━━━━━━━━━━━━━━━━\n🏆 ÓTIMO GLOBAL (MODI): {custo_otimo:.2f}"
            except Exception as e:
                txt_otimo = f"\n(Erro no MODI: {e})"
                custo_otimo = 0

            msg = "RESULTADOS DAS HEURÍSTICAS:\n"
            msg += "\n".join([f"{i+1}. {r[0]}: {r[1]:.2f}" for i,r in enumerate(res)])
            msg += "\n" + txt_otimo
            
            if custo_otimo > 0:
                gap = res[0][1] - custo_otimo
                if gap > 0.001:
                    msg += f"\n\nCONCLUSÃO:\nA melhor heurística ({res[0][0]}) custa\n{res[0][1] - custo_otimo:.2f} a mais que o ótimo."
                else:
                    msg += f"\n\nCONCLUSÃO:\nA heurística '{res[0][0]}' encontrou\na solução ótima de primeira."

            messagebox.showinfo("Ranking de Eficiência", msg)

# =============================================================================
# APP PRINCIPAL
# =============================================================================
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("TCC - Solver de Transportes")
        self.geometry("1100x700")
        self.container = ctk.CTkFrame(self, fg_color=COR_BG)
        self.container.pack(fill="both", expand=True)
        self.cache_solver = None
        self.abrir_menu()

    def abrir_menu(self):
        self.trocar_tela(lambda p, c: TelaMenuPrincipal(p, c))

    def abrir_hub(self):
        self.trocar_tela(lambda p, c: TelaMenuTutorial(p, c))

    def abrir_solver(self):
        self.trocar_tela(lambda p, c: TelaSolver(p, c))

    def abrir_teoria(self):
        self.trocar_tela(lambda p, c: TelaTeoria(p, c))

    def abrir_metodos(self):
        self.trocar_tela(lambda p, c: TelaMetodos(p, c))

    def trocar_tela(self, construtor_tela):
        for w in self.container.winfo_children():
            w.destroy()
        obj = construtor_tela(self.container, self)
        obj.pack(fill="both", expand=True)

class TelaMenuPrincipal(ctk.CTkFrame):
    def __init__(self, master, app_controller):
        super().__init__(master, fg_color=COR_BG)
        self.app = app_controller
        ctk.CTkLabel(self, text="📦 O Problema do Transporte", font=("Roboto", 40, "bold"), text_color="white").pack(pady=(80, 10))
        ctk.CTkLabel(self, text="Sistema Educacional de Pesquisa Operacional", font=("Roboto", 20), text_color="gray").pack(pady=(0, 50))
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack()
        ctk.CTkButton(grid, text="SOLVER\n(Prático)", width=350, height=180, fg_color=COR_CARD, hover_color="#444", font=("bold",24), command=self.app.abrir_solver).grid(row=0, column=0, padx=30)
        ctk.CTkButton(grid, text="TUTORIAL\n(Teórico)", width=350, height=180, fg_color=COR_CARD, hover_color="#444", font=("bold",24), command=self.app.abrir_hub).grid(row=0, column=1, padx=30)
        ctk.CTkLabel(self, text="Desenvolvido por Arnaldo da Costa Nascimento - 2025", font=("Roboto", 14), text_color="gray").pack(side="bottom", pady=20)

if __name__ == "__main__":
    App().mainloop()