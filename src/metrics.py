import numpy as np


def rank_metrics(sim, true_idx, ks=(1, 3, 5)):
    """
    sim:      array of shape (n_queries, n_faqs), higher = more similar
    true_idx: array of length n_queries, the column index of the correct FAQ
    Returns Recall@k for each k, plus MRR.
    """
    true_idx = np.asarray(true_idx)
    true_scores = sim[np.arange(len(true_idx)), true_idx]
    # rank of the correct FAQ = 1 + number of FAQs scored higher than it
    ranks = (sim > true_scores[:, None]).sum(axis=1) + 1

    results = {f"Recall@{k}": float((ranks <= k).mean()) for k in ks}
    results["MRR"] = float((1.0 / ranks).mean())
    return results