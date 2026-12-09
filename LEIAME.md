# OpenLib Explorer (AP3 - CK0442)

Aplicação analítica em **Python + Streamlit** para pesquisa, exploração e análise de dados bibliográficos usando as APIs públicas da **Open Library** (Search, Authors e Subjects).

## Estrutura do Projeto

```text
openlib-explorer/
├── app.py                  # Ponto de entrada Streamlit
├── requirements.txt        # Dependências do projeto
├── LEIAME.md               # Instruções de instalação, execução e testes
├── src/
│   ├── exceptions.py       # Exceções customizadas (Isaac)
│   ├── models.py           # Classes de domínio (Isaac)
│   ├── api_client.py       # Cliente das 3 APIs da Open Library (Isaac)
│   ├── processing.py       # Limpeza, filtros e agregações funcionais (Emanuelle)
│   ├── charts.py           # Geradores de gráficos Plotly (João Victor)
│   └── ui/
│       ├── tab_livros.py   # Aba 1: Pesquisa de Livros (Pedro Ryan)
│       ├── tab_autores.py  # Aba 2: Explorador de Autores (Pedro Ryan)
│       └── tab_assuntos.py # Aba 3: Panorama por Assunto (João Victor)
└── tests/
    ├── test_models.py      # Testes dos modelos (Thyego)
    ├── test_api_client.py  # Testes do cliente API com mocks (Thyego)
    └── test_processing.py  # Testes do processamento de dados (Thyego)
```

## Como Instalar e Executar

### 1. Criar e ativar o ambiente virtual

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 3. Executar a aplicação

```bash
streamlit run app.py
```

### 4. Executar os testes automatizados

```bash
pytest
```

## Equipe

- **Isaac (Backend / APIs & POO):** `src/exceptions.py`, `src/models.py`, `src/api_client.py`
- **Emanuelle (Dados & Prog. Funcional):** `src/processing.py`
- **João Victor (Visualização & Aba Assuntos):** `src/charts.py`, `src/ui/tab_assuntos.py`
- **Pedro Ryan (Frontend Streamlit - Core & Abas 1-2):** `app.py`, `src/ui/tab_livros.py`, `src/ui/tab_autores.py`
- **Thyego (QA, Testes & Documentação):** `tests/*`, `requirements.txt`, `LEIAME.md`
