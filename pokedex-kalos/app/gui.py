"""JANELA PRINCIPAL (Tkinter): abas + ações + download dos dados.

Esta camada NÃO tem regras do jogo: ela chama o Treinador (models.py), que decide
o que pode ou não ser feito, e só mostra o resultado ao usuário.
"""
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from app.listas import AbaPokedex, criar_tabela
from app.models import ColecaoCheiaError, Treinador
from app.painel import PainelDetalhes
from app.pokeapi import PRIMEIRO, ULTIMO, baixar_pokemon


class App(tk.Tk):
    """A janela. Herda de tk.Tk, ou seja, a própria classe É a janela."""

    def __init__(self, repo):
        super().__init__()
        self.title("Pokédex de Kalos - 6ª Geração")
        self.geometry("950x560")

        # --- dados ---
        self.repo = repo
        # Catálogo: dicionário {numero: Pokemon}, para achar uma espécie rapidamente.
        self.catalogo = {p.numero: p for p in repo.listar_pokemon()}
        self.treinador = Treinador(repo)
        self.treinador.carregar(self.catalogo)   # recupera Time e Box salvos

        # --- o que está selecionado agora ---
        self.sel_pokemon = None   # espécie selecionada
        self.sel_captura = None   # captura selecionada (None quando vem da aba Pokédex)

        self.criar_tela()
        self.atualizar_listas()

        # Se faltam Pokémon no banco, oferece baixar (300 ms depois, com a janela já aberta).
        if len(self.catalogo) < ULTIMO - PRIMEIRO + 1:
            self.after(300, self.perguntar_download)

    # ---------- construção da tela ----------
    def criar_tela(self):
        # Barra do topo: título, botão de download e texto de status.
        topo = ttk.Frame(self, padding=8)
        topo.pack(fill="x")
        ttk.Label(topo, text="Pokédex de Kalos", font=("Arial", 18, "bold")).pack(side="left")
        ttk.Button(topo, text="Baixar dados", command=self.baixar_dados).pack(side="right")
        self.lbl_status = ttk.Label(topo, text="")
        self.lbl_status.pack(side="right", padx=10)

        # Área central: abas à esquerda, painel de detalhes à direita.
        meio = ttk.Frame(self, padding=8)
        meio.pack(fill="both", expand=True)

        self.abas = ttk.Notebook(meio)
        self.abas.pack(side="left", fill="both", expand=True)
        # Ao trocar de aba, limpa a seleção para não mostrar dados da aba anterior.
        self.abas.bind("<<NotebookTabChanged>>", lambda e: self.mostrar(None, None))

        # Aba 1: Pokédex (componente pronto, em listas.py).
        self.aba_dex = AbaPokedex(self.abas, self.catalogo, self.ao_selecionar)
        self.abas.add(self.aba_dex, text="Pokédex")

        # Abas 2, 3 e 4: Time, Box e Favoritos têm as mesmas colunas.
        colunas = ["Nome", "Espécie", "Tipos", "Total"]
        self.aba_time = ttk.Frame(self.abas)
        self.aba_box = ttk.Frame(self.abas)
        self.aba_fav = ttk.Frame(self.abas)
        self.abas.add(self.aba_time, text="Meu Time")
        self.abas.add(self.aba_box, text="Box")
        self.abas.add(self.aba_fav, text="Favoritos")
        self.tree_time = criar_tabela(self.aba_time, colunas, self.ao_selecionar)
        self.tree_box = criar_tabela(self.aba_box, colunas, self.ao_selecionar)
        self.tree_fav = criar_tabela(self.aba_fav, colunas, self.ao_selecionar)

        # Painel lateral: passamos qual função cada botão deve chamar.
        self.painel = PainelDetalhes(meio, {
            "Capturar": self.capturar,
            "Mover Time <-> Box": self.mover,
            "Favoritar / Desfavoritar": self.favoritar,
            "Dar apelido": self.renomear,
            "Soltar": self.soltar,
        })
        self.painel.pack(side="right", fill="y", padx=(8, 0))

    # ---------- listas e seleção ----------
    def atualizar_listas(self):
        """Refaz todas as tabelas e os títulos das abas. Chamada após qualquer mudança."""
        t = self.treinador
        self.aba_dex.preencher()
        self.preencher_capturas(self.tree_time, t.time.itens)
        self.preencher_capturas(self.tree_box, t.box.itens)
        self.preencher_capturas(self.tree_fav, t.favoritos())
        # O título das abas mostra a ocupação, ex.: "Meu Time (3/6)".
        self.abas.tab(self.aba_time, text=f"Meu Time ({len(t.time.itens)}/{t.time.limite})")
        self.abas.tab(self.aba_box, text=f"Box ({len(t.box.itens)}/{t.box.limite})")
        self.mostrar(None, None)

    def preencher_capturas(self, tabela, capturas):
        """Mostra uma lista de PokemonCapturado (usada para Time, Box e Favoritos)."""
        tabela.delete(*tabela.get_children())
        for c in capturas:
            estrela = "★ " if c.favorito else ""
            # Aqui o iid é o id da captura (não o número da espécie).
            tabela.insert("", "end", iid=str(c.id), values=(
                estrela + c.nome(), c.pokemon.nome.title(),
                " / ".join(c.pokemon.tipos_pt()), c.pokemon.total()))

    def ao_selecionar(self, evento):
        """Chamada quando o usuário clica em uma linha de qualquer tabela."""
        tabela = evento.widget   # qual tabela gerou o evento
        if not tabela.selection():
            return
        id = int(tabela.selection()[0])
        if tabela is self.aba_dex.tabela:
            self.mostrar(self.catalogo[id], None)   # Pokédex: o id é o número da espécie
        else:
            c = self.treinador.buscar(id)           # Time/Box/Favoritos: o id é o da captura
            self.mostrar(c.pokemon, c)

    def mostrar(self, pokemon, captura):
        """Guarda a seleção atual e atualiza o painel lateral."""
        self.sel_pokemon = pokemon
        self.sel_captura = captura
        apelido = captura.nome() if captura else None
        self.painel.mostrar(pokemon, apelido)

    # ---------- ações (chamadas pelos botões do painel) ----------
    def capturar(self):
        # Só faz sentido capturar quem está selecionado na Pokédex (sem captura associada).
        if self.sel_pokemon is None or self.sel_captura is not None:
            return messagebox.showinfo("Capturar", "Selecione um Pokémon na aba Pokédex.")
        try:
            c = self.treinador.capturar(self.sel_pokemon)
        except ColecaoCheiaError as erro:   # a regra de negócio avisa que não há espaço
            return messagebox.showwarning("Sem espaço", str(erro))
        onde = "Time" if c.local == "time" else "Box"
        messagebox.showinfo("Capturado!", f"{c.pokemon.nome.title()} foi para o(a) {onde}.")
        self.atualizar_listas()

    def exige_captura(self):
        """As ações abaixo exigem um Pokémon capturado selecionado. Avisa se não houver."""
        if self.sel_captura is None:
            messagebox.showinfo("Atenção", "Selecione um Pokémon do Time, da Box ou dos Favoritos.")
            return False
        return True

    def mover(self):
        if self.exige_captura():
            try:
                self.treinador.mover(self.sel_captura)
            except ColecaoCheiaError as erro:
                return messagebox.showwarning("Sem espaço", str(erro))
            self.atualizar_listas()

    def favoritar(self):
        if self.exige_captura():
            self.treinador.alternar_favorito(self.sel_captura)
            self.atualizar_listas()

    def renomear(self):
        if self.exige_captura():
            apelido = simpledialog.askstring("Apelido", "Novo apelido (vazio remove):")
            if apelido is not None:   # None = o usuário cancelou a janelinha
                self.treinador.renomear(self.sel_captura, apelido)
                self.atualizar_listas()

    def soltar(self):
        if self.exige_captura():
            if messagebox.askyesno("Soltar", f"Soltar {self.sel_captura.nome()}?"):
                self.treinador.soltar(self.sel_captura)
                self.atualizar_listas()

    # ---------- download dos dados ----------
    def perguntar_download(self):
        if messagebox.askyesno("Primeiro uso", "Baixar os Pokémon de Kalos da internet?\n"
                               "(só é necessário na primeira vez)"):
            self.baixar_dados()

    def baixar_dados(self):
        """Baixa um por um os Pokémon que ainda não estão salvos no banco."""
        for numero in range(PRIMEIRO, ULTIMO + 1):
            if numero in self.catalogo:
                continue   # já temos este: não baixa de novo
            self.lbl_status.configure(text=f"Baixando {numero}/{ULTIMO}...")
            self.update()   # deixa o Tkinter redesenhar a janela (senão ela parece travada)
            try:
                pokemon = baixar_pokemon(numero)
            except Exception as erro:   # sem internet, API fora do ar etc.
                messagebox.showerror("Erro de rede", f"Não foi possível baixar:\n{erro}")
                break
            self.repo.salvar_pokemon(pokemon)   # guarda no banco para usar offline depois
            self.catalogo[numero] = pokemon
        self.lbl_status.configure(text=f"{len(self.catalogo)} Pokémon salvos")
        self.atualizar_listas()
