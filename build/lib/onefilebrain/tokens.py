"""Context-size measurement.

Both benchmark conditions are measured with the same estimator so the
comparison is apples-to-apples: tokens ~= ceil(chars / 4), the standard
rough heuristic for English text with common LLM tokenizers. The metric
that matters is the *relative* size of the context each approach must
hand to the model to answer the same question.
"""

import math


def estimate_tokens(text):
    if not text:
        return 0
    return math.ceil(len(text) / 4)
