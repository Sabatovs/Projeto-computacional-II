"""CAMADA DE PERSISTÊNCIA: guarda e recupera os dados usando SQLite.

SQLite é um banco de dados em um único arquivo (data/pokedex.db), já incluído no Python.
Duas tabelas:
    pokemon -> catálogo das espécies (cache do que veio da API, para funcionar offline)
    captura -> os Pokémon que o jogador capturou (com apelido, local e favorito)
"""
import os
import sqlite3

from app.models import Pokemon

# Caminho do arquivo: <pasta do projeto>/data/pokedex.db
CAMINHO = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "pokedex.db")


class Repositorio:
    """Única classe que conversa com o banco. O resto do programa não escreve SQL."""

    def __init__(self, caminho=CAMINHO):
        os.makedirs(os.path.dirname(caminho), exist_ok=True)   # cria a pasta data/ se faltar
        self.con = sqlite3.connect(caminho)
        self.con.row_factory = sqlite3.Row   # permite ler colunas pelo nome: linha["numero"]
        # CREATE TABLE IF NOT EXISTS: só cria as tabelas na primeira execução.
        self.con.executescript("""
            CREATE TABLE IF NOT EXISTS pokemon (
                numero INTEGER PRIMARY KEY, nome TEXT, tipos TEXT,
                stats TEXT, altura REAL, peso REAL, sprite BLOB);
            CREATE TABLE IF NOT EXISTS captura (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero INTEGER REFERENCES pokemon(numero),
                apelido TEXT, local TEXT, favorito INTEGER DEFAULT 0);
        """)

    def _executar(self, sql, params=()):
        """Executa um comando e grava (commit). Os `?` são preenchidos por `params`,
        o que evita erros e ataques de SQL injection."""
        cursor = self.con.execute(sql, params)
        self.con.commit()
        return cursor

    # ---------- tabela pokemon (catálogo) ----------
    def salvar_pokemon(self, p):
        # Listas viram texto separado por vírgula: ["fire","flying"] -> "fire,flying"
        tipos = ",".join(p.tipos)
        stats = ",".join(str(x) for x in p.stats)
        self._executar("INSERT OR REPLACE INTO pokemon VALUES (?,?,?,?,?,?,?)",
                       (p.numero, p.nome, tipos, stats, p.altura, p.peso, p.sprite))

    def listar_pokemon(self):
        """Lê o catálogo e devolve objetos Pokemon (faz o caminho inverso do salvar)."""
        pokemons = []
        for r in self.con.execute("SELECT * FROM pokemon ORDER BY numero"):
            stats = [int(x) for x in r["stats"].split(",")]   # "45,49" -> [45, 49]
            pokemons.append(Pokemon(r["numero"], r["nome"], r["tipos"].split(","),
                                    stats, r["altura"], r["peso"], r["sprite"]))
        return pokemons

    # ---------- tabela captura (CRUD dos Pokémon do jogador) ----------
    def inserir_captura(self, numero, local):                      # CREATE
        return self._executar("INSERT INTO captura (numero, local) VALUES (?,?)",
                              (numero, local)).lastrowid           # id gerado pelo banco

    def listar_capturas(self):                                     # READ
        return self.con.execute("SELECT * FROM captura ORDER BY id").fetchall()

    def atualizar_local(self, id, local):                          # UPDATE
        self._executar("UPDATE captura SET local=? WHERE id=?", (local, id))

    def atualizar_favorito(self, id, favorito):                    # UPDATE
        self._executar("UPDATE captura SET favorito=? WHERE id=?", (int(favorito), id))

    def atualizar_apelido(self, id, apelido):                      # UPDATE
        self._executar("UPDATE captura SET apelido=? WHERE id=?", (apelido, id))

    def remover_captura(self, id):                                 # DELETE
        self._executar("DELETE FROM captura WHERE id=?", (id,))
