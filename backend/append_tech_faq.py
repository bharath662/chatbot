#!/usr/bin/env python3
"""Append generated variants from `tech_faq.csv` to `backend/faq_dataset.csv`.

Usage: python3 append_tech_faq.py --src tech_faq.csv --out faq_dataset.csv --add 200
"""
import argparse
import csv
import re
from pathlib import Path


def normalize_root(q):
    q = q.strip()
    q = re.sub(r"[?]+$", "", q)
    q_low = q.lower()
    q_low = re.sub(r"^(how do i\s+|how to\s+|what is\s+|what's\s+|what to do if\s+|why is\s+)", "", q_low)
    return q_low.strip()


def make_variants(question):
    root = normalize_root(question)
    variants = []
    variants.append(question.rstrip('?') + '?')
    variants.append(f"How can I {root}?")
    variants.append(f"What's the best way to {root}?")
    variants.append(f"Steps to {root}?")
    variants.append(f"I need help with {root}.")
    variants.append(f"Can someone tell me how to {root}?")
    variants.append(f"Troubleshooting steps for {root}.")
    variants.append(f"How do I troubleshoot {root}?")
    variants.append(f"Is there a guide to {root}?")
    return list(dict.fromkeys(variants))


def append_variants(src_path, out_path, add=200):
    with open(src_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        templates = [(r['question'].strip(), r['answer'].strip()) for r in reader]

    # find current max id in out_path
    max_id = 0
    if out_path.exists():
        with open(out_path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for r in reader:
                try:
                    iid = int(r.get('id', 0))
                    if iid > max_id:
                        max_id = iid
                except Exception:
                    continue

    rows_to_append = []
    i = max_id + 1
    t_idx = 0
    while len(rows_to_append) < add:
        q, a = templates[t_idx % len(templates)]
        vars = make_variants(q)
        for v in vars:
            if len(rows_to_append) >= add:
                break
            rows_to_append.append((i, v, a))
            i += 1
        t_idx += 1

    # append to CSV
    write_header = not out_path.exists()
    with open(out_path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(['id', 'question', 'answer'])
        for r in rows_to_append:
            writer.writerow(r)

    return len(rows_to_append)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--src', default='tech_faq.csv')
    parser.add_argument('--out', default='faq_dataset.csv')
    parser.add_argument('--add', type=int, default=200)
    args = parser.parse_args()

    base = Path(__file__).parent
    src = base / args.src
    out = base / args.out
    if not src.exists():
        print('Source templates not found:', src)
        return

    count = append_variants(src, out, add=args.add)
    print(f'Appended {count} rows to {out}')


if __name__ == '__main__':
    main()
