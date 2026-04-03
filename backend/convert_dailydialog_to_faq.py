#!/usr/bin/env python3
"""
Convert DailyDialog CSVs in `backend/archive/` into a FAQ-style CSV suitable
for `import_faq.py` which expects columns like: id,question,answer

Rules:
- Extract utterances from the `dialog` field using regex capturing single- or
  double-quoted segments.
- Create Q->A pairs from adjacent utterances within each dialog.
- Skip empty utterances and very short ones.
- Back up existing `faq_dataset.csv` before overwriting.
"""
import csv
import os
import re
from glob import glob
from datetime import datetime

ROOT = os.path.dirname(__file__)
ARCHIVE_DIR = os.path.join(ROOT, "archive")
OUT_PATH = os.path.join(ROOT, "faq_dataset.csv")

utterance_re = re.compile(r"'([^']*)'|\"([^\"]*)\"")

def extract_utterances(cell):
    if not cell:
        return []
    matches = utterance_re.findall(cell)
    # each match is a tuple (group1, group2) where one is non-empty
    utts = [ (g1 or g2).strip() for g1,g2 in matches ]
    # filter empties
    utts = [u for u in utts if u and not u.isspace()]
    return utts

def process_file(path, start_id):
    pairs = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader, None)
        for row in reader:
            if not row:
                continue
            dialog_cell = row[0]
            utts = extract_utterances(dialog_cell)
            # create Q->A from adjacent utterances
            for i in range(len(utts)-1):
                q = utts[i].replace('\n',' ').strip()
                a = utts[i+1].replace('\n',' ').strip()
                if len(q) < 2 or len(a) < 2:
                    continue
                pairs.append((start_id, q, a))
                start_id += 1
    return pairs, start_id

def main():
    # find files
    files = []
    for name in ("train.csv", "validation.csv", "test.csv"):
        p = os.path.join(ARCHIVE_DIR, name)
        if os.path.exists(p):
            files.append(p)
    if not files:
        print("No DailyDialog files found in backend/archive/. Place train.csv/validation.csv/test.csv there.")
        return 1

    # backup existing FAQ file if present
    if os.path.exists(OUT_PATH):
        ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        bk = OUT_PATH.replace('.csv', f'.backup.{ts}.csv')
        os.rename(OUT_PATH, bk)
        print(f"Backed up existing faq_dataset.csv -> {bk}")

    all_pairs = []
    cur_id = 1
    for p in files:
        print("Processing", p)
        pairs, cur_id = process_file(p, cur_id)
        all_pairs.extend(pairs)

    print(f"Writing {len(all_pairs)} Q->A pairs to {OUT_PATH}")
    with open(OUT_PATH, 'w', newline='', encoding='utf-8') as out:
        writer = csv.writer(out)
        writer.writerow(["id","question","answer"])
        for pid, q, a in all_pairs:
            writer.writerow([pid, q, a])

    print("Done.")
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
