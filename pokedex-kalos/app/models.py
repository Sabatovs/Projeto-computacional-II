"""CAMADA DE DOMÍNIO: as classes que representam o "mundo" do programa.

Aqui não existe interface gráfica nem banco de dados. Só as regras.
Isso facilita testar e explicar: qualquer pessoa lê este arquivo e entende o jogo.
"""

# Dicionário usado para traduzir os tipos que vêm da API (em inglês) para português.
TIPOS_PT = {
    "normal": "Normal", "fire": "Fogo", "water": "Água", "electric": "Elétrico",
    "grass": "Planta", "ice": "Gelo", "fighting": "Lutador", "poison": "Veneno",
    "ground": "Terra", "flying": "Voador", "psychic": "Psíquico", "bug": "Inseto",
    "rock": "Pedra", "ghost": "Fantasma", "dragon": "Dragão", "dark": "Sombrio",
    "steel": "Aço", "fairy": "Fada",
}

# Nome de cada atributo, na mesma ordem em que a API entrega os números.
NOMES_STATS = ["HP", "Ataque", "Defesa", "Atq. Esp.", "Def. Esp.", "Velocidade"]


class ColecaoCheiaError(Exception):
    """Exceção própria: lançada quando tentamos colocar um Pokémon em um lugar cheio."""


class Pokemon:
    """Uma ESPÉCIE de Pokémon, como aparece na Pokédex (ex.: Chespin, número 650).

    É só informação: não muda durante o jogo.
    """

    def __init__(self, numero, nome, tipos, stats, altura, peso, sprite):
        self.numero = numero    # número na Pokédex nacional (650 a 721 em Kalos)
        self.nome = nome        # ex.: "chespin"
        self.tipos = tipos      # lista, ex.: ["fire", "flying"]
        self.stats = stats      # lista com 6 números, na ordem de NOMES_STATS
        self.altura = altura    # em metros
        self.peso = peso        # em kg
        self.sprite = sprite    # bytes da imagem PNG (pode ser None)

    def total(self):
        """Soma dos 6 atributos (usada para comparar a força geral)."""
        return sum(self.stats)

    def tipos_pt(self):
        """Tipos traduzidos. Se não achar no dicionário, devolve o próprio texto."""
        return [TIPOS_PT.get(t, t) for t in self.tipos]


class PokemonCapturado:
    """Um Pokémon que o JOGADOR capturou.

    Usa COMPOSIÇÃO/ASSOCIAÇÃO: guarda uma referência à espécie (`pokemon`) e acrescenta
    dados do jogador: apelido, se é favorito e onde está (time ou box).
    Assim, dois Charizard capturados são objetos diferentes, mas apontam para a mesma espécie.
    """

    def __init__(self, pokemon, id, apelido=None, favorito=False, local="box"):
        self.pokemon = pokemon    # a espécie (objeto Pokemon)
        self.id = id              # identificador único (vem do banco de dados)
        self.apelido = apelido    # texto ou None
        self.favorito = favorito  # True/False
        self.local = local        # "time" ou "box"

    def nome(self):
        """Nome a ser exibido: o apelido, se existir; senão o nome da espécie."""
        return self.apelido or self.pokemon.nome.title()


class Colecao:
    """CLASSE BASE de qualquer lugar que guarda Pokémon capturados, com limite.

    Time e Box HERDAM desta classe: reaproveitam adicionar/remover/cheia e só
    mudam os valores de `limite`, `local` e `nome`.
    """
    limite = 0   # será redefinido nas subclasses
    local = ""   # texto salvo no banco: "time" ou "box"
    nome = ""    # usado nas mensagens de erro

    def __init__(self):
        self.itens = []   # lista de PokemonCapturado

    def cheia(self):
        return len(self.itens) >= self.limite

    def adicionar(self, capturado):
        # POLIMORFISMO: `self.limite` vale 6 no Time e 60 na Box, o mesmo código serve aos dois.
        if self.cheia():
            raise ColecaoCheiaError(f"{self.nome} está cheio(a)!")
        capturado.local = self.local   # o Pokémon passa a "saber" onde está
        self.itens.append(capturado)

    def remover(self, capturado):
        self.itens.remove(capturado)


class Time(Colecao):
    """Equipe principal: no máximo 6 Pokémon."""
    limite = 6
    local = "time"
    nome = "O Time"


class Box(Colecao):
    """Armazenamento: guarda os Pokémon que não cabem no Time."""
    limite = 60
    local = "box"
    nome = "A Box"


class Treinador:
    """O jogador. Concentra as REGRAS do jogo e pede ao repositório para salvar.

    Tem um Time e uma Box (COMPOSIÇÃO: sem o Treinador, eles não fazem sentido).
    A interface gráfica só chama estes métodos; não conhece as regras.
    """

    def __init__(self, repo):
        self.repo = repo      # objeto Repositorio (injetado, assim é fácil trocar/testar)
        self.time = Time()
        self.box = Box()

    def carregar(self, catalogo):
        """Ao abrir o programa: recria Time e Box a partir do que está salvo no banco.

        `catalogo` é um dicionário {numero: Pokemon} com todas as espécies.
        """
        for linha in self.repo.listar_capturas():
            pokemon = catalogo.get(linha["numero"])
            if pokemon:   # ignora se a espécie não estiver no catálogo
                c = PokemonCapturado(pokemon, linha["id"], linha["apelido"],
                                     bool(linha["favorito"]))
                self.colecao(linha["local"]).adicionar(c)

    def colecao(self, local):
        """Converte o texto "time"/"box" no objeto correspondente."""
        return self.time if local == "time" else self.box

    def todos(self):
        return self.time.itens + self.box.itens

    def favoritos(self):
        return [c for c in self.todos() if c.favorito]

    def buscar(self, id):
        """Acha um Pokémon capturado pelo id. Devolve None se não existir."""
        for c in self.todos():
            if c.id == id:
                return c

    def capturar(self, pokemon):
        """Regra do jogo: vai para o Time; se o Time estiver cheio, vai para a Box."""
        destino = self.box if self.time.cheia() else self.time
        if destino.cheia():
            raise ColecaoCheiaError("Time e Box estão cheios!")
        # Primeiro salva no banco (que gera o id) e depois cria o objeto em memória.
        id = self.repo.inserir_captura(pokemon.numero, destino.local)
        c = PokemonCapturado(pokemon, id)
        destino.adicionar(c)
        return c

    def mover(self, c):
        """Troca o Pokémon de lugar: do Time para a Box ou da Box para o Time."""
        origem = self.colecao(c.local)
        destino = self.box if origem is self.time else self.time
        destino.adicionar(c)   # se o destino estiver cheio, lança erro ANTES de remover
        origem.remover(c)
        self.repo.atualizar_local(c.id, c.local)

    def soltar(self, c):
        self.colecao(c.local).remover(c)
        self.repo.remover_captura(c.id)

    def alternar_favorito(self, c):
        c.favorito = not c.favorito   # inverte True/False
        self.repo.atualizar_favorito(c.id, c.favorito)

    def renomear(self, c, apelido):
        c.apelido = apelido.strip() or None   # texto vazio vira None (remove o apelido)
        self.repo.atualizar_apelido(c.id, c.apelido)
