import asyncio
from unittest.mock import MagicMock, patch

from mcp_server.tools.expense_items import expense_items
from mcp_server.tools.expense_summary import expense_summary


def _fake_conn(row=None):
    conn = MagicMock()
    cursor = MagicMock()
    cursor.fetchone.return_value = row
    conn.cursor.return_value = cursor
    conn.is_connected.return_value = True
    return conn


def test_expense_summary_retorna_total_e_quantidade():
    conn = _fake_conn({"total": 250.0, "quantidade_transacoes": 5})
    with patch("mcp_server.tools.expense_summary.create_connection", return_value=conn):
        resultado = asyncio.run(expense_summary({"period": "janeiro 2026"}))

    texto = resultado[0].text
    assert "R$ 250.00" in texto
    assert "Compras: 5" in texto


def test_expense_summary_periodo_invalido():
    resultado = asyncio.run(expense_summary({"period": ""}))
    assert "Não foi possível interpretar o período" in resultado[0].text


def test_expense_items_retorna_item():
    conn = _fake_conn({"total": 42.90, "quantidade_transacoes": 2})
    with patch("mcp_server.tools.expense_items.create_connection", return_value=conn):
        resultado = asyncio.run(expense_items({"item": "leite", "period": "janeiro 2026"}))

    texto = resultado[0].text
    assert "leite" in texto.lower()
    assert "R$ 42.90" in texto


def test_expense_items_sem_item_retorna_erro():
    resultado = asyncio.run(expense_items({"period": "janeiro 2026"}))
    assert "não foi fornecido" in resultado[0].text.lower()


def test_expense_items_sem_registro_retorna_mensagem():
    conn = _fake_conn(None)
    with patch("mcp_server.tools.expense_items.create_connection", return_value=conn):
        resultado = asyncio.run(expense_items({"item": "cerveja", "period": "janeiro 2026"}))

    assert "Não encontrei registros" in resultado[0].text
