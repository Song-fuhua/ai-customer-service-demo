"""从单轮对话中提取回复与用量，按模型累计已知值。"""


def parse_response(response):
    """把一条非流式响应整理成业务记录。没有有效答复时交给上层处理。"""
    try:
        answer = response["choices"][0]["message"]["content"]
        model = response["model"]
    except (KeyError, IndexError, TypeError):
        raise ValueError("模型响应缺少回答或模型名") from None

    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("模型返回了空回答")
    if not isinstance(model, str) or not model.strip():
        raise ValueError("模型名无效")

    usage = response.get("usage")
    if not isinstance(usage, dict):
        usage = {}

    return {
        "model": model,
        "answer": answer.strip(),
        "total_tokens": usage.get("total_tokens"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
    }


def tokens_by_model(records):
    """按模型累计已知用量。records 里是上面函数的返回值。"""
    totals = {}
    for record in records:
        model = record["model"]
        total_tokens = record["total_tokens"]
        if total_tokens is not None:
            totals[model] = totals.get(model, 0) + total_tokens
    return totals
