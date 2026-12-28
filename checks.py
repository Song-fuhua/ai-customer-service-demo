"""客服响应解析与用量汇总的 14 项离线检查。"""
from copy import deepcopy

from demo import load_samples
from usage_io import build_records
from report import parse_response, tokens_by_model


def verify(title, items):
    print(f"\n{title}")
    passed = 0
    for name, function, data, expected in items:
        try:
            actual = function(deepcopy(data))
            if actual == expected:
                print("  通过  ", name)
                passed += 1
            else:
                print(f"  待完成  {name}，预期 {expected}，得到 {actual}")
        except Exception as error:
            # 一条出错时继续检查其他场景，方便比较差异。
            print(f"  请排查  {name}，{type(error).__name__}，{error}")
    print(f"  {passed}/{len(items)} 项通过")
    return passed == len(items)


def read_counts(response):
    record = parse_response(response)
    fields = ("prompt_tokens", "completion_tokens", "total_tokens")
    return tuple(record.get(key, "缺少字段") for key in fields)


def with_usage(usage):
    response = {"model": "测试模型", "choices": [{"message": {"content": "收到"}}]}
    if usage != "缺失":
        response["usage"] = usage
    return response


def run():
    samples = load_samples()
    step1 = verify("输入、输出、合计", [
        ("键盘咨询", read_counts, samples[0]["response"], (86, 32, 118)),
        ("只有部分用量", read_counts, with_usage({"prompt_tokens": 7}), (7, None, None)),
        ("用量为 null", read_counts, with_usage(None), (None, None, None)),
        ("缺少 usage", read_counts, with_usage("缺失"), (None, None, None)),
        ("输出确实为 0", read_counts, with_usage({
            "prompt_tokens": 9, "completion_tokens": 0, "total_tokens": 9
        }), (9, 0, 9)),
    ])

    step2 = verify("按模型累计已知用量", [
        ("同一模型多次调用", tokens_by_model, [
            {"model": "A", "total_tokens": 10},
            {"model": "B", "total_tokens": 30},
            {"model": "A", "total_tokens": 15},
        ], {"A": 25, "B": 30}),
        ("未知用量不计入", tokens_by_model, [
            {"model": "A", "total_tokens": 8},
            {"model": "A", "total_tokens": None},
            {"model": "B", "total_tokens": None},
        ], {"A": 8}),
        ("用量 0 仍保留模型", tokens_by_model, [{"model": "C", "total_tokens": 0}], {"C": 0}),
        ("空列表", tokens_by_model, [], {}),
        ("四条样例联调", lambda rows: tokens_by_model([parse_response(s["response"]) for s in rows]),
         samples, {"deepseek-flash": 200, "deepseek-v4-pro": 96}),
    ])
    return step1 and step2


def check(name, records, expected):
    # 用副本运行，以便检查传入函数的那份数据是否被意外修改。
    trial = deepcopy(records)
    try:
        actual = tokens_by_model(trial)
    except Exception as error:
        print(f"需排查 · {name}  {type(error).__name__}  {error}")
        return False

    if trial != records:
        print(f"需排查 · {name}  函数改动了传入的记录。")
        return False
    if actual != expected:
        print(f"需排查 · {name}")
        print("  预期", expected)
        print("  实际", actual)
        return False
    if not isinstance(actual, dict) or any(type(value) is not int for value in actual.values()):
        print(f"需排查 · {name}  请用字典返回整数用量，注意 False 和 0 的区别。")
        return False

    print(f"通过 · {name}  {actual}")
    return True


def extra():
    print("补充检查")
    records = build_records(load_samples())
    cases = [
        ("四条报表记录", records, {"deepseek-flash": 200, "deepseek-v4-pro": 96}),
        ("同一模型先未知，再报 0，最后又未知", [
            {"model": "甲", "total_tokens": None},
            {"model": "甲", "total_tokens": 0},
            {"model": "甲", "total_tokens": None},
        ], {"甲": 0}),
        ("有答复，但全部用量未知", [
            {"model": "乙", "total_tokens": None, "answer": "收到"},
            {"model": "丙", "total_tokens": None, "answer": "已记录"},
        ], {}),
        ("两个模型交替出现，中间有未知用量", [
            {"model": "蓝", "total_tokens": 17},
            {"model": "绿", "total_tokens": 6},
            {"model": "蓝", "total_tokens": None},
            {"model": "绿", "total_tokens": 5},
            {"model": "蓝", "total_tokens": 9},
        ], {"蓝": 26, "绿": 11}),
    ]
    passed = 0
    for name, records, expected in cases:
        if check(name, records, expected):
            passed += 1
    print(f"补充验收 {passed}/{len(cases)} 项通过")
    return passed == len(cases)


if __name__ == "__main__":
    basic_ok = run()
    extra_ok = extra()
    if not (basic_ok and extra_ok):
        raise SystemExit(1)
    print("14 项离线检查全部通过")
