from sentence_transformers import SentenceTransformer

from src.config import MODEL_NAME, MAX_SEQ_LENGTH

_model = None


def get_model():
    """Load the model once and reuse it."""
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
        _model.max_seq_length = MAX_SEQ_LENGTH
    return _model


def encode(texts, batch_size=64, show_progress=False):
    """Return L2-normalised embeddings, so dot product = cosine similarity."""
    model = get_model()
    return model.encode(
        list(texts),
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=show_progress,
        convert_to_numpy=True,
    )