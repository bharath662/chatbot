#!/usr/bin/env python3
"""Generate an expanded IT FAQ CSV (500 rows) from `it_faq.csv` templates.

Usage: python3 generate_it_faq.py --src it_faq.csv --out faq_dataset.csv --n 500
"""
import argparse
import csv
import re
from pathlib import Path


def normalize_root(q):
    q = q.strip()
    q = re.sub(r"[?]+$", "", q)
    q_low = q.lower()
    # remove common leading phrases
    q_low = re.sub(r"^(how do i\s+|how to\s+|what is\s+|what's\s+|what to do if\s+|why is\s+)", "", q_low)
    return q_low.strip()


def make_variants(question):
    root = normalize_root(question)
    variants = []
    # original
    variants.append(question.rstrip('?') + '?')
    # common rephrasings
    variants.append(f"How can I {root}?")
    variants.append(f"What's the best way to {root}?")
    variants.append(f"Steps to {root}?")
    variants.append(f"I need help with {root}.")
    variants.append(f"Can someone tell me how to {root}?")
    variants.append(f"Why won't my system {root}?")
    variants.append(f"Troubleshooting steps for {root}.")
    variants.append(f"How do I troubleshoot {root}?")
    variants.append(f"Is there a guide to {root}?")
    return variants


def expand(src_path, out_path, n=500):
    rows = []
    with open(src_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        templates = [(r['question'].strip(), r['answer'].strip()) for r in reader]

    i = 1
    t_idx = 0
    # cycle through templates and generate variants until n reached
    while len(rows) < n:
        q, a = templates[t_idx % len(templates)]
        variants = make_variants(q)
        for v in variants:
            if len(rows) >= n:
                break
            rows.append((i, v, a))
            i += 1
        t_idx += 1

    # write CSV
    with open(out_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'question', 'answer'])
        for r in rows:
            writer.writerow(r)

    return len(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--src', default='it_faq.csv')
    parser.add_argument('--out', default='faq_dataset.csv')
    parser.add_argument('--n', type=int, default=500)
    args = parser.parse_args()

    base = Path(__file__).parent
    src = base / args.src
    out = base / args.out
    if not src.exists():
        print('Source template not found:', src)
        return

    count = expand(src, out, n=args.n)
    print(f'Wrote {count} rows to {out}')


if __name__ == '__main__':
    main()
