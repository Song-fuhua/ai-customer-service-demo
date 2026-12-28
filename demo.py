"""离线演示。只读取本地样例，在临时目录校验导出的报表。"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import shop
from report import parse_response, tokens_by_model
from usage_io import build_records, read_samples, save_records


def build_payload(messages):
    return {'model': 'deepseek-flash', 'messages': messages, 'thinking': {'type': 'disabled'}, 'stream': False, 'max_tokens': 256}


CATALOG = (
    "手机 3000 元，库存 10。电脑 6000 元，库存 5。耳机 200 元，库存 20。"
    "键盘 300 元，库存 8。鼠标 100 元，库存 12。"
)


def build_messages(question):
    instructions = (
        "你是数码店客服。用简短中文回复，只依据本次商品清单。"
        "数量不足时说明差多少。没有记录的信息请顾客联系人工确认。"
        "不要承诺补货时间、配送或已下单。商品清单如下。"
    )
    return [
        {"role": "system", "content": instructions + CATALOG},
        {"role": "user", "content": question},
    ]


def load_samples():
    path = Path(__file__).with_name("samples.json")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def inspect_sample():
    sample = load_samples()[0]
    payload = build_payload(build_messages(sample["question"]))
    print("① 待发送的请求体（本地预览，未发送）")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print("② 固定的教学响应（修改提示词不会改变这个样例）")
    print(json.dumps(sample["response"], ensure_ascii=False, indent=2))
    print("③ 程序整理后的记录")
    print(parse_response(sample["response"]))


def show_reply(question, record):
    print(f"\n顾客  {question}")
    print("客服 ", record["answer"])
    counts = []
    for label, key in [("输入", "prompt_tokens"), ("输出", "completion_tokens"), ("合计", "total_tokens")]:
        count = record.get(key)
        counts.append(f"{label} {count if count is not None else '未知'}")
    print(f"用量  {record['model']}  |  " + "  ".join(counts))


def replay():
    print("离线回放 · 不联网，回复和 Token 数为模拟数据")
    records = []
    for sample in load_samples():
        record = parse_response(sample["response"])
        show_reply(sample["question"], record)
        records.append(record)

    totals = tokens_by_model(records)
    print("\n各模型已知 Token 总量", totals or "暂无汇总")
    print("用量未知的答复数", sum(r["total_tokens"] is None for r in records))


def export_check():
    with TemporaryDirectory() as folder:
        path = Path(folder) / "usage.json"
        samples = load_samples()
        records = build_records(samples)
        save_records(path, records)
        if len(samples) != len(records) or read_samples(path) != records:
            raise ValueError("导出的数据与原始记录不一致")
        print("JSON 报表回读校验通过，共", len(records), "条")


def show_shop():
    paid = shop.filter_paid_orders(shop.orders)
    totals = shop.calculate_customer_totals(paid)
    print("已付款订单数", len(paid))
    print("按顾客汇总实付金额", shop.order(totals))
    print("实付合计", sum(totals.values()), "元")
    print("原始库存", shop.analyze_inventory(shop.products))
    updated = [dict(p) for p in shop.products]
    for p in updated:
        if p["name"] == "键盘":
            p["stock"] = 8
    updated.append({"name": "鼠标", "price": 100, "stock": 12})
    print("调整后库存", shop.analyze_inventory(updated))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inspect", action="store_true", help="查看请求体、固定响应和解析结果")
    if parser.parse_args().inspect:
        inspect_sample()
    else:
        replay()
        export_check()
        show_shop()
