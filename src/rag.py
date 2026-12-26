from pathlib import Path
from typing import List, Tuple

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_policies() -> List[Tuple[str, str]]:
    """Load all fictional IT policy markdown files from data/."""
    policies = []
    for path in sorted(DATA_DIR.glob("*.md")):
        policies.append((path.name, path.read_text(encoding="utf-8")))
    return policies


def retrieve_relevant_policies(question: str, top_k: int = 2) -> List[Tuple[str, str]]:
    """Return top matching policies using simple keyword overlap."""
    query_words = {
        w.strip(".,?!:;()[]\"'").lower()
        for w in question.split()
        if len(w.strip(".,?!:;()[]\"'")) > 2
    }
    if not query_words:
        return []

    scored = []
    for name, content in load_policies():
        content_lower = content.lower()
        score = sum(1 for word in query_words if word in content_lower)
        if score > 0:
            scored.append((score, name, content))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [(name, content) for _, name, content in scored[:top_k]]
