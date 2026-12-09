"""Baixa dados da PokéAPI (https://pokeapi.co), uma API REST gratuita de Pokémon.

Uma API REST funciona assim: acessamos uma URL e recebemos os dados em formato JSON.
Exemplo: https://pokeapi.co/api/v2/pokemon/650  ->  dados do Chespin.
"""
import json
import urllib.request

from app.models import Pokemon

# A 6ª geração (Kalos) vai do Chespin (#650) ao Volcanion (#721).
PRIMEIRO, ULTIMO = 650, 721


def _baixar(url):
    """Acessa uma URL e devolve o conteúdo em bytes (serve para JSON e para imagem)."""
    # A API pede que informemos quem está acessando (cabeçalho User-Agent).
    pedido = urllib.request.Request(url, headers={"User-Agent": "pokedex-kalos"})
    with urllib.request.urlopen(pedido, timeout=15) as resposta:
        return resposta.read()


def baixar_pokemon(numero):
    """Baixa um Pokémon pelo número e devolve um objeto Pokemon."""
    texto = _baixar(f"https://pokeapi.co/api/v2/pokemon/{numero}")
    dados = json.loads(texto)   # transforma o JSON em dicionários e listas do Python

    # A API entrega os atributos na ordem: hp, attack, defense, sp.attack, sp.defense, speed.
    stats = [s["base_stat"] for s in dados["stats"]]
    tipos = [t["type"]["name"] for t in dados["types"]]

    # A imagem é outra URL: baixamos os bytes para guardar no banco e usar offline.
    url_imagem = dados["sprites"]["front_default"]
    imagem = _baixar(url_imagem) if url_imagem else None

    # A API dá altura em decímetros e peso em hectogramas, por isso dividimos por 10.
    return Pokemon(dados["id"], dados["name"], tipos, stats,
                   dados["height"] / 10, dados["weight"] / 10, imagem)
