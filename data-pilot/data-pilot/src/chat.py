"""Camada 4 - Chat: integração com o OpenRouter usando tool calling."""
import os

from dotenv import load_dotenv
from openai import OpenAI

from src.tools import TOOLS, execute_tool

load_dotenv()

SYSTEM_PROMPT = (
    "Você é o Data Pilot, assistente de análise de vendas. Responda sempre em "
    "português do Brasil. NUNCA calcule nem invente números: para qualquer dado, "
    "chame uma das ferramentas disponíveis e explique o resultado retornado. "
    "Formate valores em reais como R$ 1.234,56. Se a pergunta não puder ser "
    "respondida pelas ferramentas, diga isso com clareza."
)
MAX_ROUNDS = 4  # evita loop infinito de chamadas de ferramenta


def _client() -> OpenAI:
    key = os.getenv("OPENROUTER_API_KEY")
    if not key or key == "sua_chave_aqui":
        raise RuntimeError("Defina OPENROUTER_API_KEY no arquivo .env")
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key)


def ask(question: str, df, history: list[dict] | None = None) -> tuple[str, list[str]]:
    """Responde a pergunta. Retorna (texto, lista de ferramentas usadas)."""
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")
    client = _client()
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += history or []
    messages.append({"role": "user", "content": question})
    used: list[str] = []

    for _ in range(MAX_ROUNDS):
        resp = client.chat.completions.create(model=model, messages=messages, tools=TOOLS)
        msg = resp.choices[0].message
        if not msg.tool_calls:
            return (msg.content or "").strip(), used

        messages.append(msg.model_dump(exclude_none=True))
        for call in msg.tool_calls:
            used.append(call.function.name)
            result = execute_tool(call.function.name, call.function.arguments, df)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    return "Não consegui concluir a resposta. Tente reformular a pergunta.", used
