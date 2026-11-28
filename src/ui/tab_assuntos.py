"""
Aba 3 — Panorama por Assunto (Subjects API).
Responsável: Dev 3
"""

import streamlit as st

from src.api_client import OpenLibraryClient


ASSUNTOS_SUGERIDOS = [
    "science_fiction",
    "history",
    "python",
    "fantasy",
    "data_science",
]


def render(client: OpenLibraryClient) -> None:
    st.subheader("Panorama por Assunto")
    st.info("🚧 Em construção (Dev 3): conectar Subjects API, KPIs do acervo, dispersão, ranking de autores e tabela.")

    # TODO (Dev 3):
    # 1. Seletor de assuntos sugeridos ou campo para digitar qualquer assunto em inglês.
    # 2. Função cacheada com @st.cache_data chamando client.buscar_por_assunto(...).
    # 3. Tratar EmptyResultsError, ResourceNotFoundError e APIConnectionError.
    # 4. Exibir KPIs (work_count, amostra analisada, média de edições).
    # 5. Renderizar gráfico de dispersão (charts.grafico_dispersao_edicoes) e barras (top 10 autores).
    # 6. Exibir tabela resumo das obras mais editadas no assunto.
