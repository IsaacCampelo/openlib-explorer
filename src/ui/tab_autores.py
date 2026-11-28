"""
Aba 2 — Explorador de Autores (Authors API).
Responsável: Dev 4
"""

import streamlit as st

from src.api_client import OpenLibraryClient


def render(client: OpenLibraryClient) -> None:
    st.subheader("Explorador de Autores")
    st.info("🚧 Em construção (Dev 4): conectar Authors API, ficha do autor, KPIs, gráfico de barras/rosca e lista de obras.")

    # TODO (Dev 4):
    # 1. Ler author_key selecionada via st.session_state (vinda da Aba 1) ou permitir busca direta.
    # 2. Função cacheada com @st.cache_data chamando client.buscar_autor_por_chave(...).
    # 3. Tratar ResourceNotFoundError, APIConnectionError e campos ausentes ('Não informado').
    # 4. Exibir ficha do autor (nome, nascimento/falecimento, biografia) e KPIs.
    # 5. Renderizar gráfico de barras (top 10 assuntos) e gráfico de rosca (proporção de obras catalogadas).
    # 6. Exibir tabela/lista de obras do autor.
