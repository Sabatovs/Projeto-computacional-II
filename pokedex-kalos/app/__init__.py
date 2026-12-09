"""Pacote `app`: contém todo o código do programa.

Este arquivo pode ficar vazio. A simples existência dele diz ao Python que a pasta
`app/` é um pacote, o que permite escrever `from app.models import Pokemon`.

Organização em camadas (cada arquivo tem uma responsabilidade):
    models.py    -> regras e classes do domínio (Pokemon, Time, Box, Treinador)
    database.py  -> salvar e ler dados no SQLite (persistência)
    pokeapi.py   -> baixar dados da internet (PokéAPI)
    gui.py       -> janela principal (abas, ações e download)
    listas.py    -> tabela reutilizável e aba da Pokédex (busca e filtro)
    painel.py    -> painel lateral de detalhes (imagem, atributos e botões)
"""
