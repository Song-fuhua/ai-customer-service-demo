"""读写本地 JSON 报表。"""
import json

from report import parse_response


def read_samples(path):
    """接收文件路径，读出并返回整个 JSON 文件里的数据。"""
    with open(path, 'r', encoding='utf-8') as f:
        read_data = json.load(f)
        return read_data


def build_records(samples):
    records = []
    for sample in samples:
        record = parse_response(sample['response'])
        records.append({'model': record['model'], 'total_tokens': record['total_tokens']})
    return records


def save_records(path, records):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
