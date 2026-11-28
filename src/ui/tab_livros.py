"""
Aba 1 — Pesquisa de Livros (Search API).
Responsável: Dev 4
"""

import streamlit as st

from src.api_client import OpenLibraryClient


def render(client: OpenLibraryClient) -> None:
    st.subheader("Pesquisa de Livros")
    st.info("🚧 Em construção (Dev 4): conectar Search API, filtros dinâmicos, KPIs, tabela, gráfico de linha e ponte para Aba 2.")

    # TODO (Dev 4):
    # 1. Input de termo, seletor de campo ('q', 'title', 'author') e limite (20 a 100).
    # 2. Função cacheada com @st.cache_data chamando client.buscar_livros(...).
    # 3. Tratamento de EmptyResultsError (st.warning) e APIConnectionError (st.error).
    # 4. Filtros dinâmicos (intervalo de anos, idioma, checkbox e-book) usando processing.filtrar_livros.
    # 5. 4 KPIs (st.metric), tabela interativa (st.dataframe) e gráfico de linha (charts.grafico_linha_decadas).
    # 6. Selectbox de autores encontrados + botão 'Explorar este autor' salvando author_key em st.session_state.
