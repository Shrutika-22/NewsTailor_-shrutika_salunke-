import logging
import math
import numpy as np
from typing import List, Dict, Any, Set

logger = logging.getLogger(__name__)


class MetricsService:

    @staticmethod
    def compute_ndcg(recommended_ids: List[str], relevant_ids: Set[str], k: int = 10) -> float:
        if not recommended_ids or not relevant_ids:
            return 0.0

        recommended_ids = recommended_ids[:k]

        dcg = 0.0
        for i, article_id in enumerate(recommended_ids):
            rel = 1.0 if article_id in relevant_ids else 0.0
            dcg += rel / math.log2(i + 2)

        ideal_hits = min(len(relevant_ids), k)
        idcg = 0.0
        for i in range(ideal_hits):
            idcg += 1.0 / math.log2(i + 2)

        if idcg == 0:
            return 0.0

        return dcg / idcg

    @staticmethod
    def compute_entropy(topic_counts: Dict[int, float]) -> float:
        if not topic_counts:
            return 0.0

        total = sum(topic_counts.values())
        if total <= 0:
            return 0.0

        entropy = 0.0
        for count in topic_counts.values():
            p = count / total
            if p > 0:
                entropy -= p * math.log2(p)

        return entropy

    @staticmethod
    def compute_intra_list_diversity(embeddings: List[np.ndarray]) -> float:
        if len(embeddings) < 2:
            return 0.0

        emb_matrix = np.array(embeddings)
        norms = np.linalg.norm(emb_matrix, axis=1, keepdims=True)
        norms = np.maximum(norms, 1e-10)
        normalized = emb_matrix / norms

        similarity_matrix = np.dot(normalized, normalized.T)

        n = len(embeddings)
        total_distance = 0.0
        pairs = 0
        for i in range(n):
            for j in range(i + 1, n):
                cosine_dist = 1.0 - similarity_matrix[i][j]
                total_distance += cosine_dist
                pairs += 1

        if pairs == 0:
            return 0.0

        return total_distance / pairs

    @staticmethod
    def compute_coverage(recommended_topic_ids: Set[int], total_topics: int = 10) -> float:
        if total_topics == 0:
            return 0.0
        return len(recommended_topic_ids) / total_topics

    @staticmethod
    def compute_surprise(user_history_embeddings: List[np.ndarray], recommended_embeddings: List[np.ndarray]) -> float:
        if not user_history_embeddings or not recommended_embeddings:
            return 0.0

        history_centroid = np.mean(np.array(user_history_embeddings), axis=0)
        h_norm = np.linalg.norm(history_centroid)
        if h_norm < 1e-10:
            return 0.0
        history_centroid /= h_norm

        total_surprise = 0.0
        for emb in recommended_embeddings:
            e_norm = np.linalg.norm(emb)
            if e_norm < 1e-10:
                continue
            normalized_emb = emb / e_norm
            cos_sim = np.dot(history_centroid, normalized_emb)
            total_surprise += (1.0 - cos_sim)

        return total_surprise / len(recommended_embeddings)
