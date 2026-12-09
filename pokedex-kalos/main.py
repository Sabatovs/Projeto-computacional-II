"""Pra funcionar digite isso aqui no terminal `python main.py` ae ele vai abrir o programa."""
from app.database import Repositorio   # camada de persistência (SQLite)
from app.gui import App                # janela principal

if __name__ == "__main__":
    repo = Repositorio()   # abre (ou cria) o arquivo data/pokedex.db
    App(repo).mainloop()   # mostra a janela e fica esperando os cliques do usuário
