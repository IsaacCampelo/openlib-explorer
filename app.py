"""
Ponto de entrada da aplicação OpenLib Explorer (Streamlit).
Responsável: Pedro Ryan
"""
from __future__ import annotations

import streamlit as st

from src.api_client import OpenLibraryClient
from src.ui import tab_assuntos, tab_autores, tab_livros


def _renderizar_sidebar() -> None:
    """Exibe informações rápidas do projeto e controle de cache na barra lateral."""
    with st.sidebar:
        st.header("Sobre o projeto")
        st.write(
            "**OpenLib Explorer** consulta dados bibliográficos em tempo real "
            "das APIs públicas da Open Library:"
        )
        st.markdown(
            "- **Search API** — Pesquisa de Livros\n"
            "- **Authors API** — Explorador de Autores\n"
            "- **Subjects API** — Panorama por Assunto"
        )
        st.divider()
        if st.button("Limpar cache de consultas", width="stretch"):
            st.cache_data.clear()
            st.toast("Cache de consultas limpo.")


def _renderizar_aba(modulo, client: OpenLibraryClient) -> None:
    """Renderiza uma aba isolando apenas módulos ainda não implementados."""
    try:
        modulo.render(client)
    except NotImplementedError as erro:
        st.warning(f"Funcionalidade aguardando implementação de outro módulo: {erro}")


def main() -> None:
    st.set_page_config(
        page_title="OpenLib Explorer",
        page_icon="📚",
        layout="wide",
    )

    st.session_state.setdefault("author_key", None)

    st.title("📚 OpenLib Explorer")
    st.caption(
        "Exploração e análise de dados bibliográficos via Open Library APIs (TPCD - CK0442)"
    )

    _renderizar_sidebar()
    client = OpenLibraryClient()

    aba_livros, aba_autores, aba_assuntos = st.tabs([
        "🔎 Pesquisa de Livros",
        "✍️ Explorador de Autores",
        "🏷️ Panorama por Assunto",
    ])

    with aba_livros:
        _renderizar_aba(tab_livros, client)

    with aba_autores:
        _renderizar_aba(tab_autores, client)

    with aba_assuntos:
        _renderizar_aba(tab_assuntos, client)


if __name__ == "__main__":
    main()