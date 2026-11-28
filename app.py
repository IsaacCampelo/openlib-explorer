"""
Ponto de entrada da aplicação OpenLib Explorer (Streamlit).
Responsável: Dev 4
"""

import streamlit as st

from src.api_client import OpenLibraryClient
from src.ui import tab_assuntos, tab_autores, tab_livros


def main() -> None:
    st.set_page_config(
        page_title="OpenLib Explorer",
        page_icon="📚",
        layout="wide",
    )

    st.title("📚 OpenLib Explorer")
    st.caption("Exploração e análise de dados bibliográficos via Open Library APIs (TPCD - CK0442)")

    client = OpenLibraryClient()

    aba_livros, aba_autores, aba_assuntos = st.tabs([
        "🔎 Pesquisa de Livros",
        "✍️ Explorador de Autores",
        "🏷️ Panorama por Assunto",
    ])

    with aba_livros:
        tab_livros.render(client)

    with aba_autores:
        tab_autores.render(client)

    with aba_assuntos:
        tab_assuntos.render(client)


if __name__ == "__main__":
    main()
