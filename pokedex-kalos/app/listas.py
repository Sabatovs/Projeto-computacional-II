"""Componentes de lista reutilizados pela janela: a função `criar_tabela` e a aba Pokédex."""
import tkinter as tk
from tkinter import ttk

from app.models import TIPOS_PT


def criar_tabela(pai, colunas, ao_selecionar):
    """Cria uma tabela (Treeview) com as colunas informadas. Usada nas 4 abas.

    `ao_selecionar` é a função chamada quando o usuário clica em uma linha.
    """
    tabela = ttk.Treeview(pai, columns=colunas, show="headings", selectmode="browse")
    for coluna in colunas:
        tabela.heading(coluna, text=coluna)
        tabela.column(coluna, width=100)
    tabela.pack(fill="both", expand=True)
    tabela.bind("<<TreeviewSelect>>", ao_selecionar)
    return tabela


class AbaPokedex(ttk.Frame):
    """Aba com campo de busca, filtro por tipo e a tabela de todos os Pokémon."""

    def __init__(self, pai, catalogo, ao_selecionar):
        super().__init__(pai)
        self.catalogo = catalogo   # dicionário {numero: Pokemon} (o mesmo objeto da janela)

        # --- barra de filtros ---
        filtros = ttk.Frame(self, padding=5)
        filtros.pack(fill="x")

        ttk.Label(filtros, text="Buscar:").pack(side="left")
        self.var_busca = tk.StringVar()
        # trace_add: toda vez que o texto muda, a lista é refeita (busca em tempo real).
        self.var_busca.trace_add("write", lambda *args: self.preencher())
        ttk.Entry(filtros, textvariable=self.var_busca, width=18).pack(side="left", padx=5)

        ttk.Label(filtros, text="Tipo:").pack(side="left")
        self.var_tipo = tk.StringVar(value="Todos")
        combo = ttk.Combobox(filtros, textvariable=self.var_tipo, state="readonly", width=11,
                             values=["Todos"] + sorted(TIPOS_PT.values()))
        combo.pack(side="left", padx=5)
        combo.bind("<<ComboboxSelected>>", lambda e: self.preencher())

        # --- tabela ---
        self.tabela = criar_tabela(self, ["Nº", "Nome", "Tipos", "Total"], ao_selecionar)

    def preencher(self):
        """Mostra os Pokémon do catálogo, aplicando a busca e o filtro de tipo."""
        self.tabela.delete(*self.tabela.get_children())   # limpa a tabela
        busca = self.var_busca.get().strip().lower()
        tipo = self.var_tipo.get()
        for numero in sorted(self.catalogo):
            p = self.catalogo[numero]
            if busca and busca not in p.nome and busca != str(p.numero):
                continue   # não bate com a busca: pula
            if tipo != "Todos" and tipo not in p.tipos_pt():
                continue   # não é do tipo escolhido: pula
            # iid = identificador da linha; usamos o número para saber qual foi clicada.
            self.tabela.insert("", "end", iid=str(p.numero), values=(
                p.numero, p.nome.title(), " / ".join(p.tipos_pt()), p.total()))
