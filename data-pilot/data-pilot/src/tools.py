"""Camada 5 - Ferramentas: descrição (para o modelo) + executor (para o Python)."""
import json

from src import metrics

_CATEGORIA = {
    "type": "object",
    "properties": {
        "categoria": {
            "type": "string",
            "description": "Categoria de produto para filtrar (ex.: Eletronicos). "
                           "Omita para considerar todas as categorias.",
        }
    },
    "required": [],
}


def _tool(name: str, description: str) -> dict:
    return {"type": "function",
            "function": {"name": name, "description": description, "parameters": _CATEGORIA}}


# A DESCRIÇÃO é o que guia a escolha do modelo: seja específico e distinto.
TOOLS = [
    _tool("receita_total",
          "Retorna o faturamento total em reais (R$) dos pedidos concluídos. "
          "Use para perguntas como 'quanto vendemos?' ou 'qual a receita?'."),
    _tool("total_pedidos",
          "Retorna a quantidade de pedidos concluídos. "
          "Use para 'quantos pedidos tivemos?'."),
    _tool("ticket_medio",
          "Retorna o ticket médio em reais (R$): receita dividida pelo número "
          "de pedidos concluídos. Use para 'qual o valor médio por pedido?'."),
    _tool("clientes_unicos",
          "Retorna quantos clientes DIFERENTES fizeram pedidos concluídos. "
          "Use para 'quantos clientes compraram?'."),
    _tool("taxa_cancelamento",
          "Retorna o percentual (%) de pedidos cancelados sobre o total de pedidos. "
          "Use para 'quantos % foram cancelados?'."),
    _tool("receita_media_por_cliente",
          "Retorna a receita média em reais (R$) gerada por cada cliente único. "
          "Use para 'quanto cada cliente gasta em média?'."),
]

_FUNCS = {
    "receita_total": (metrics.receita_total, "R$"),
    "total_pedidos": (metrics.total_pedidos, "pedidos"),
    "ticket_medio": (metrics.ticket_medio, "R$"),
    "clientes_unicos": (metrics.clientes_unicos, "clientes"),
    "taxa_cancelamento": (metrics.taxa_cancelamento, "%"),
    "receita_media_por_cliente": (metrics.receita_media_por_cliente, "R$"),
}


def execute_tool(name: str, arguments: str | dict, df) -> str:
    """Executa a ferramenta pedida pelo modelo e devolve JSON com o resultado."""
    if name not in _FUNCS:
        return json.dumps({"erro": f"Ferramenta desconhecida: {name}"})
    try:
        args = json.loads(arguments) if isinstance(arguments, str) else (arguments or {})
    except json.JSONDecodeError:
        args = {}
    func, unidade = _FUNCS[name]
    valor = func(df, args.get("categoria"))
    return json.dumps({
        "ferramenta": name,
        "categoria": args.get("categoria") or "todas",
        "valor": round(valor, 2),
        "unidade": unidade,
    }, ensure_ascii=False)
