#!/usr/bin/env python3
import argparse
from pathlib import Path
import pandas as pd

from chatbotapp.ai.tfidf_model import TFIDFModel
from chatbotapp.ai.preprocessor import preprocess


def load_df(path: Path):
    df = pd.read_csv(path)
    df = df.dropna(subset=["question", "answer"])
    return df


def evaluate(df, test_frac=0.2, seed=42, batch_size=512, topk=5):
    df = df.sample(frac=1, random_state=seed).reset_index(drop=True)

    df['a_proc'] = df['answer'].astype(str).apply(preprocess)

    n = len(df)
    n_test = int(n * test_frac)

    test_df = df.iloc[:n_test].copy()
    test_df['q_proc'] = test_df['question'].astype(str).apply(preprocess)

    corpus = df['a_proc'].tolist()

    ans_to_idx = {}
    for i, a in enumerate(corpus):
        if a not in ans_to_idx:
            ans_to_idx[a] = i

    model = TFIDFModel(corpus)

    total = len(test_df)
    topk_count = 0
    rr_sum = 0.0

    queries = test_df['q_proc'].tolist()
    golds = test_df['a_proc'].tolist()

    sims = model.batch_similarity(queries)

    for i in range(len(queries)):
        row = sims[i]
        gold = golds[i]

        if gold not in ans_to_idx:
            continue

        gold_idx = ans_to_idx[gold]
        rank = 1 + int((row > row[gold_idx]).sum())

        if rank <= topk:
            topk_count += 1

        rr_sum += 1.0 / rank

    return {
        'n_test': total,
        'topk_acc': round(topk_count / total * 100, 2),
        'mrr': round(rr_sum / total, 4),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', default='faq_dataset.csv')
    args = parser.parse_args()

    data_path = Path(__file__).parent / args.data

    if not data_path.exists():
        print("Dataset not found:", data_path)
        return

    df = load_df(data_path)
    res = evaluate(df)

    print("\n===== FINAL EVALUATION =====")
    print(f"Test size: {res['n_test']}")
    print(f"Top-5 Accuracy: {res['topk_acc']}%")
    print(f"MRR: {res['mrr']}")


if __name__ == "__main__":
    main()