"""Retrieval and threshold evaluation metrics."""

import numpy as np


def compute_pair_metrics(sim_matrix: np.ndarray, threshold: float) -> dict[str, float]:
    """Compute top-1, top-5, MRR, recall@threshold, and false-match rate for an NxN similarity matrix."""
    diag = np.diag(sim_matrix)
    ranks = (sim_matrix > diag[:, None]).sum(axis=1) + 1
    off_diag_max = np.where(np.eye(len(sim_matrix), dtype=bool), -2.0, sim_matrix).max(axis=1)
    return {
        "top1": float((ranks == 1).mean()),
        "top5": float((ranks <= 5).mean()),
        "mrr": float((1.0 / ranks).mean()),
        "recall_at_threshold": float((diag >= threshold).mean()),
        "false_match_rate": float((off_diag_max >= threshold).mean()),
    }
