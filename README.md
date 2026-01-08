# Solver de Transportes - TCC

![Status](https://img.shields.io/badge/Status-Concluído-green) ![Python](https://img.shields.io/badge/Python-3.10-blue) ![License](https://img.shields.io/badge/License-MIT-yellow)

## 📌 Sobre o Projeto
Software educacional desenvolvido como Trabalho de Conclusão de Curso (TCC) para o Bacharelado em Ciência da Computação na **Universidade Estadual do Ceará (UECE)**.

O objetivo da ferramenta é apoiar o ensino de **Pesquisa Operacional**, oferecendo um "Laboratório Virtual" para a resolução do Problema do Transporte. Diferente de solvers comerciais, este software foca na **didática**, narrando o passo a passo da decisão lógica de cada algoritmo.

## 🚀 Funcionalidades
- **Simulação Passo a Passo:** Visualização detalhada de como o algoritmo preenche a tabela (Tableau).
- **Tratamento de Degenerescência:** Aplicação automática do Artifício Épsilon (ε).
- **Módulo Teórico:** Glossário integrado com os conceitos fundamentais.
- **Ranking de Eficiência:** Comparação de custo entre diferentes heurísticas.

## 🧠 Algoritmos Implementados
### Fase 1: Soluções Iniciais (Heurísticas)
* **Canto Noroeste:** Método posicional básico.
* **Custo Mínimo (Greedy):** Foco no menor custo imediato.
* **Aproximação de Vogel (VAM):** Baseado em penalidades.
* **Método de Russell:** Comparação de custos relativos (índices Δ).
* **Aleatório:** Linha de base para comparação (Benchmarking).

### Fase 2: Otimização (Solução Exata)
* **Método MODI (Modified Distribution):** Teste de otimalidade via teoria da dualidade.

## 🛠️ Tecnologias Utilizadas
* **Linguagem:** Python 3.10
* **Interface Gráfica:** CustomTkinter (Modern GUI)
* **Cálculos Matriciais:** NumPy (Álgebra Linear)

## 📦 Como Rodar o Projeto

1. Clone o repositório:
   ```bash
   git clone [https://github.com/arnaldocosta95/solver-transportes-tcc.git](https://github.com/arnaldocosta95/solver-transportes-tcc.git)