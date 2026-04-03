#!/usr/bin/env python3
"""Fetch Q/A pairs from Server Fault (Stack Exchange) and save as CSV.

Uses only the Python standard library to avoid extra dependencies.

Output: backend/serverfault_qa.csv with columns: id,question,answer
"""
import argparse
import csv
import json
import time
import urllib.parse
import urllib.request
import re
from pathlib import Path


API_BASE = 'https://api.stackexchange.com/2.3'


def fetch_json(url, params):
    qs = urllib.parse.urlencode(params)
    full = url + '?' + qs
    with urllib.request.urlopen(full) as resp:
        return json.load(resp)


def strip_html(s):
    if s is None:
        return ''
    # remove HTML tags
    text = re.sub(r'<[^>]+>', '', s)
    # unescape HTML entities roughly
    text = text.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
    return text.strip()


def fetch_pairs(target=1000, pagesize=100, sleep=0.5):
    out = []
    page = 1
    # we'll fetch questions sorted by votes to get high-quality answers
    while len(out) < target:
        print(f'Fetching questions page {page}...')
        q_params = {
            'page': page,
            'pagesize': pagesize,
            'order': 'desc',
            'sort': 'votes',
            'site': 'serverfault',
        }
        q_url = API_BASE + '/questions'
        data = fetch_json(q_url, q_params)
        items = data.get('items', [])
        if not items:
            break

        qids = [str(q['question_id']) for q in items]
        ids_chunk = ';'.join(qids)

        # fetch answers for these questions
        a_params = {
            'pagesize': 100,
            'order': 'desc',
            'sort': 'votes',
            'site': 'serverfault',
            'filter': 'withbody',
        }
        a_url = API_BASE + f'/questions/{ids_chunk}/answers'
        a_data = fetch_json(a_url, a_params)
        answers = a_data.get('items', [])

        # index answers by question_id
        ans_by_q = {}
        for a in answers:
            qid = a.get('question_id')
            if qid is None:
                continue
            ans_by_q.setdefault(qid, []).append(a)

        for q in items:
            qid = q['question_id']
            title = strip_html(q.get('title', ''))
            # prefer accepted answer
            chosen = None
            if 'accepted_answer_id' in q and q['accepted_answer_id']:
                aid = q['accepted_answer_id']
                for a in ans_by_q.get(qid, []):
                    if a.get('answer_id') == aid:
                        chosen = a
                        break
            if chosen is None:
                # choose top-scoring answer if available
                cand = ans_by_q.get(qid, [])
                if cand:
                    chosen = sorted(cand, key=lambda x: x.get('score', 0), reverse=True)[0]

            if chosen is None:
                continue

            ans_text = strip_html(chosen.get('body', ''))
            out.append((qid, title, ans_text))
            if len(out) >= target:
                break

        page += 1
        time.sleep(sleep)

    return out


def save_csv(rows, path: Path):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'question', 'answer'])
        for r in rows:
            writer.writerow(r)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', type=int, default=1000)
    parser.add_argument('--out', default='serverfault_qa.csv')
    args = parser.parse_args()

    rows = fetch_pairs(target=args.target)
    out_path = Path(__file__).parent / args.out
    save_csv(rows, out_path)
    print(f'Saved {len(rows)} Q/A pairs to {out_path}')


if __name__ == '__main__':
    main()
