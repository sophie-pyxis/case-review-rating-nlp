"""Synthetic Brazilian Portuguese reviews. They test the pipeline, not the language."""

from __future__ import annotations

import numpy as np
import pandas as pd

PHRASES = {
    1: ["péssimo, não funciona", "veio quebrado", "dinheiro jogado fora", "não recomendo"],
    2: ["qualidade ruim", "decepcionou", "demorou muito e é fraco", "esperava mais"],
    3: ["razoável", "cumpre o básico", "nada demais", "é ok pelo preço"],
    4: ["muito bom", "gostei bastante", "boa qualidade", "atende bem"],
    5: ["excelente, amei", "perfeito", "superou as expectativas", "recomendo muito"],
}
NEUTRAL = ["comprei para presente", "chegou na terça", "a cor é azul", "uso todos os dias"]


def reviews(rows: int = 6000, products: int = 300, seed: int = 3) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rating = rng.choice([1, 2, 3, 4, 5], rows, p=[0.20, 0.06, 0.12, 0.25, 0.37])
    texts = []
    for value in rating:
        # Real reviewers disagree on what a star means: one in four writes like a neighbour.
        shown = int(np.clip(value + rng.choice([-1, 0, 0, 0, 0, 0, 0, 1]), 1, 5))
        parts = [rng.choice(PHRASES[shown]), rng.choice(NEUTRAL)]
        rng.shuffle(parts)
        texts.append(", ".join(parts))
    return pd.DataFrame(
        {
            "product_id": rng.integers(0, products, rows),
            "text": texts,
            "rating": rating,
            "recommends": np.where(rating >= 4, "yes", "no"),
        }
    )
