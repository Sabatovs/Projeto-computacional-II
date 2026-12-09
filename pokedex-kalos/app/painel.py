"""Painel lateral de detalhes: imagem, atributos e botões de ação.

Está em um arquivo separado para a janela principal (gui.py) não ficar gigante.
Este painel só MOSTRA informação e dispara ações; quem decide o que fazer é a janela.
"""
import base64
import tkinter as tk
from tkinter import ttk

from app.models import NOMES_STATS


class PainelDetalhes(ttk.LabelFrame):
    """Herda de LabelFrame (um quadro com título), então pode ser colocado na janela."""

    def __init__(self, pai, acoes):
        """`acoes` é um dicionário {texto do botão: função a chamar quando clicar}."""
        super().__init__(pai, text="Detalhes", padding=10, width=260)
        self.pack_propagate(False)   # mantém a largura fixa, mesmo com pouco conteúdo
        self.imagem = None           # guardamos a imagem aqui, senão o Tkinter a apaga

        self.lbl_imagem = ttk.Label(self)
        self.lbl_imagem.pack()
        self.lbl_nome = ttk.Label(self, font=("Arial", 13, "bold"))
        self.lbl_nome.pack(pady=4)
        self.lbl_info = ttk.Label(self, justify="left")
        self.lbl_info.pack(pady=4)

        # Cria um botão para cada item do dicionário `acoes`.
        for texto, funcao in acoes.items():
            ttk.Button(self, text=texto, command=funcao).pack(fill="x", pady=2)

        self.mostrar(None)   # começa vazio

    def mostrar(self, pokemon, apelido=None):
        """Exibe os dados de um Pokémon. Com `None`, limpa o painel."""
        if pokemon is None:
            self.lbl_imagem.configure(image="")
            self.lbl_nome.configure(text="Selecione um Pokémon")
            self.lbl_info.configure(text="")
            return

        if pokemon.sprite:
            # O Tkinter lê PNG em base64. .zoom(2) dobra o tamanho (a imagem original é pequena).
            self.imagem = tk.PhotoImage(data=base64.b64encode(pokemon.sprite)).zoom(2)
            self.lbl_imagem.configure(image=self.imagem)

        nome = apelido or pokemon.nome.title()
        self.lbl_nome.configure(text=f"#{pokemon.numero} {nome}")

        # Monta o texto do painel, linha por linha.
        linhas = [f"Tipos: {' / '.join(pokemon.tipos_pt())}",
                  f"Altura: {pokemon.altura} m    Peso: {pokemon.peso} kg", ""]
        for nome_stat, valor in zip(NOMES_STATS, pokemon.stats):   # zip junta nome e valor
            linhas.append(f"{nome_stat}: {valor}")
        linhas.append(f"Total: {pokemon.total()}")
        self.lbl_info.configure(text="\n".join(linhas))
