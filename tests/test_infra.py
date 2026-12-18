import os

import pytest

from database.connection import create_connection

IN_GITHUB_ACTIONS = os.getenv("GITHUB_ACTIONS") == "true"


def test_env_variables_exist():
    """Valida se o .env foi carregado (Pula no GitHub Actions)."""
    if IN_GITHUB_ACTIONS:
        pytest.skip("Pulando teste de .env no GitHub Actions")

    assert os.getenv("DB_HOST") is not None
    assert os.getenv("DB_NAME") is not None


def _banco_disponivel():
    try:
        conn = create_connection()
        if conn:
            conn.close()
            return True
    except Exception:
        pass
    return False


NO_DB = not _banco_disponivel()


@pytest.mark.skipif(IN_GITHUB_ACTIONS, reason="Não há banco de dados no GitHub Actions")
@pytest.mark.skipif(NO_DB, reason="MySQL não disponível localmente")
def test_database_connection():
    """Tenta estabelecer conexão real com o banco."""
    conn = create_connection()
    assert conn is not None, "Falha crítica: Não foi possível conectar ao MySQL"
    assert conn.is_connected()
    conn.close()


@pytest.mark.skipif(IN_GITHUB_ACTIONS, reason="Não há banco de dados no GitHub Actions")
@pytest.mark.skipif(NO_DB, reason="MySQL não disponível localmente")
def test_table_exists():
    """Verifica se a tabela configurada realmente existe no banco."""
    conn = create_connection()
    assert conn is not None, "Conexão não criada"

    cursor = conn.cursor()
    table_name = os.getenv("TABLE_NAME")
    cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
    result = cursor.fetchone()

    cursor.close()
    conn.close()
    assert result is not None
