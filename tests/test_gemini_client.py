import asyncio
from unittest.mock import AsyncMock, patch

import pytest

from llm.client_gemini import FinanceAgent


def _make_agent():
    return FinanceAgent(api_key="fake-api-key")


def test_ask_question_retorna_texto():
    agent = _make_agent()
    with patch(
        "llm.client_gemini.FinanceAgent._process_mcp_cycle",
        new_callable=AsyncMock,
    ) as mock_process:
        mock_process.return_value = "Gasto total: R$ 200,00"
        resultado = asyncio.run(agent.ask_question("Quanto gastei?"))

    assert "R$" in resultado


def test_ask_question_propaga_excecao():
    agent = _make_agent()
    with patch(
        "llm.client_gemini.FinanceAgent._process_mcp_cycle",
        new_callable=AsyncMock,
    ) as mock_process:
        mock_process.side_effect = Exception("API unavailable")
        with pytest.raises(Exception):
            asyncio.run(agent.ask_question("teste"))
