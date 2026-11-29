"""BGE-M3 tokenizer-based text splitting."""
from config import CHUNK_MAX_TOKENS, CHUNK_OVERLAP_TOKENS, CHUNK_TARGET_TOKENS, EMBEDDING_MODEL
from transformers import AutoTokenizer

_tokenizer = None


def get_tokenizer():
    global _tokenizer
    if _tokenizer is None:
        _tokenizer = AutoTokenizer.from_pretrained(EMBEDDING_MODEL)
    return _tokenizer


def split_text(
    text: str,
    target_tokens: int = CHUNK_TARGET_TOKENS,
    overlap_tokens: int = CHUNK_OVERLAP_TOKENS,
    max_tokens: int = CHUNK_MAX_TOKENS,
) -> list[dict]:
    """Split text into overlapping chunks using BGE-M3 token boundaries."""
    text = text.strip()
    if not text:
        return []

    target_tokens = min(target_tokens, max_tokens)
    overlap_tokens = min(overlap_tokens, max(target_tokens - 1, 0))
    tokenizer = get_tokenizer()
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[dict] = []
    current = ""

    for paragraph in paragraphs or [text]:
        candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
        candidate_ids = tokenizer.encode(candidate, add_special_tokens=False)
        if len(candidate_ids) <= target_tokens:
            current = candidate
            continue

        if current:
            chunks.extend(_split_token_buffer(current, tokenizer, target_tokens, overlap_tokens, max_tokens))
            current = ""

        if len(tokenizer.encode(paragraph, add_special_tokens=False)) <= target_tokens:
            current = paragraph
        else:
            chunks.extend(_split_token_buffer(paragraph, tokenizer, target_tokens, overlap_tokens, max_tokens))

    if current:
        chunks.extend(_split_token_buffer(current, tokenizer, target_tokens, overlap_tokens, max_tokens))

    return [{"text": chunk, "token_count": len(tokenizer.encode(chunk, add_special_tokens=False))}
            for chunk in chunks if chunk.strip()]


def _split_token_buffer(text, tokenizer, target, overlap, maximum) -> list[str]:
    ids = tokenizer.encode(text, add_special_tokens=False)
    if len(ids) <= maximum:
        windows = [ids]
    else:
        windows = []
        start = 0
        while start < len(ids):
            windows.append(ids[start:start + maximum])
            if start + maximum >= len(ids):
                break
            start += target - overlap

    output = []
    for window in windows:
        chunk = tokenizer.decode(window, skip_special_tokens=True, clean_up_tokenization_spaces=True).strip()
        if chunk:
            output.append(chunk)
    return output
