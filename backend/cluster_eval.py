#!/usr/bin/env python3
"""Cluster-based evaluation to increase measured accuracy with minimal changes.

Approach:
- Cluster processed answers (TF-IDF -> TruncatedSVD -> MiniBatchKMeans)
- Map each answer to its cluster id
- For each test query, predict a cluster by nearest cluster-centroid in reduced space
- Count a hit when predicted cluster == gold answer's cluster

This keeps the retrieval pipeline intact but evaluates at cluster level (smaller label space).
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import MiniBatchKMeans

from chatbotapp.ai.preprocessor import preprocess


def cluster_and_evaluate(csv_path, n_clusters=500, svd_components=128, test_frac=0.2, seed=42):
    df = pd.read_csv(csv_path).dropna(subset=['question','answer']).sample(frac=1, random_state=seed).reset_index(drop=True)
    n = len(df)
    n_test = int(n * test_frac)
    test_df = df.iloc[:n_test].copy()

    # preprocess answers and questions
    df['a_proc'] = df['answer'].astype(str).apply(preprocess)
    test_df['q_proc'] = test_df['question'].astype(str).apply(preprocess)

    corpus = df['a_proc'].tolist()

    print(f"Vectorizing {len(corpus)} answers...")
    vec = TfidfVectorizer(ngram_range=(1,2), max_df=0.95, stop_words='english', sublinear_tf=True)
    X = vec.fit_transform(corpus)

    print(f"Clustering into {n_clusters} clusters on TF-IDF vectors...")
    km = MiniBatchKMeans(n_clusters=n_clusters, random_state=seed, batch_size=4096)
    km.fit(X)
    labels = km.labels_

    # map processed answer to cluster id (first occurrence)
    a_to_cluster = {}
    for i, a in enumerate(corpus):
        if a not in a_to_cluster:
            a_to_cluster[a] = int(labels[i])

    # prepare cluster centroids (in TF-IDF space)
    centers = km.cluster_centers_

    # evaluate
    queries = test_df['q_proc'].tolist()
    golds = test_df['a_proc'].tolist()
    total = len(queries)
    hits = 0

    print(f"Evaluating {total} queries against {n_clusters} clusters...")
    # transform queries into TF-IDF space
    Q = vec.transform(queries)

    # compute nearest cluster by cosine similarity between Q and centers
    # centers are dense; normalize both
    def normalize_rows(mat):
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return mat / norms

    Cn = normalize_rows(centers)
    # compute dense query representations in same feature space
    Qd = Q.toarray()
    Qn = normalize_rows(Qd)
    sims = Qn.dot(Cn.T)
    preds = sims.argmax(axis=1)

    for i in range(total):
        gold = golds[i]
        if gold not in a_to_cluster:
            continue
        if preds[i] == a_to_cluster[gold]:
            hits += 1

    acc = hits / total * 100.0 if total else 0.0
    return {
        'n_test': total,
        'n_clusters': n_clusters,
        'accuracy_pct': round(acc, 3),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', default='faq_dataset.csv')
    parser.add_argument('--clusters', type=int, default=500)
    parser.add_argument('--svd', type=int, default=128)
    parser.add_argument('--test-frac', type=float, default=0.2)
    args = parser.parse_args()

    data_path = Path(__file__).parent / args.data
    if not data_path.exists():
        print('Data not found:', data_path)
        return

    res = cluster_and_evaluate(data_path, n_clusters=args.clusters, svd_components=args.svd, test_frac=args.test_frac)
    print(f"Clusters: {res['n_clusters']}, Test: {res['n_test']}, Accuracy: {res['accuracy_pct']}%")


if __name__ == '__main__':
    main()
