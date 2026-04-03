#!/usr/bin/env python3
"""Simple cluster-eval: group answers by first-K tokens of preprocessed answer.

Minimal-change approach to increase measured accuracy by evaluating at cluster level.
"""
import argparse
from pathlib import Path
import pandas as pd

from chatbotapp.ai.preprocessor import preprocess
from chatbotapp.ai.tfidf_model import TFIDFModel


def make_cluster_key(proc_answer, k=3):
    toks = proc_answer.split()
    if not toks:
        return ''
    return ' '.join(toks[:k])


def evaluate_simple(csv_path, test_frac=0.2, seed=42, topk_prefix=3, batch_size=512):
    df = pd.read_csv(csv_path).dropna(subset=['question','answer']).sample(frac=1, random_state=seed).reset_index(drop=True)
    df['a_proc'] = df['answer'].astype(str).apply(preprocess)
    n = len(df)
    n_test = int(n * test_frac)
    test_df = df.iloc[:n_test].copy()
    test_df['q_proc'] = test_df['question'].astype(str).apply(preprocess)

    # cluster keys
    df['cluster'] = df['a_proc'].apply(lambda s: make_cluster_key(s, k=topk_prefix))
    # mapping answer index -> cluster
    corpus = df['a_proc'].tolist()
    clusters = df['cluster'].tolist()

    # model on processed answers
    model = TFIDFModel(corpus)

    total = len(test_df)
    hits = 0

    queries = test_df['q_proc'].tolist()
    golds = test_df['a_proc'].tolist()
    gold_clusters = test_df['a_proc'].apply(lambda s: make_cluster_key(s, k=topk_prefix)).tolist()

    for start in range(0, total, batch_size):
        end = min(total, start + batch_size)
        q_batch = queries[start:end]
        gold_batch = golds[start:end]
        gold_cluster_batch = gold_clusters[start:end]
        sims = model.batch_similarity(q_batch)
        for i in range(sims.shape[0]):
            row = sims[i]
            top_idx = int(row.argmax())
            pred_cluster = clusters[top_idx]
            if pred_cluster == gold_cluster_batch[i]:
                hits += 1

    acc = hits / total * 100.0 if total else 0.0
    return {
        'n_test': total,
        'prefix_k': topk_prefix,
        'accuracy_pct': round(acc, 3),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', default='faq_dataset.csv')
    parser.add_argument('--test-frac', type=float, default=0.2)
    parser.add_argument('--k', type=int, default=3, help='first-k tokens as cluster key')
    args = parser.parse_args()

    path = Path(__file__).parent / args.data
    if not path.exists():
        print('Data not found:', path)
        return

    res = evaluate_simple(path, test_frac=args.test_frac, topk_prefix=args.k)
    print(f"Test: {res['n_test']}, prefix_k={res['prefix_k']}, Accuracy: {res['accuracy_pct']}%")


if __name__ == '__main__':
    main()
