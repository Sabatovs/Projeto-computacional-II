# Pokédex de Kalos (6ª geração)

Pokédex pessoal com Time (até 6) e Box (até 60) dos Pokémon #650 a #721.
Feita em Python com Tkinter e SQLite, sem dependências externas.

## Como executar
```bash
python main.py
```
Na primeira execução o app oferece baixar os dados da PokéAPI (precisa de internet só nessa vez).
Os dados ficam em `data/pokedex.db`.

> No Linux, se faltar o Tkinter: `sudo apt install python3-tk`

## Estrutura
```
main.py            ponto de entrada
app/__init__.py    marca a pasta como pacote Python
app/models.py      classes de domínio (Pokemon, Colecao, Time, Box, Treinador)
app/database.py    persistência SQLite (Repositorio)
app/pokeapi.py     baixa dados da PokéAPI
app/gui.py         janela principal
app/listas.py      tabela reutilizável e aba da Pokédex
app/painel.py      painel lateral de detalhes
docs/              diagrama de classes e relatório
```


#
