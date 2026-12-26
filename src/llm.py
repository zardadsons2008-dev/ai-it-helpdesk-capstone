from typing import List, Tuple


def generate_mock_answer(question: str, policies: List[Tuple[str, str]]) -> str:
    """Generate a grounded mock answer using retrieved IT policies (no paid API calls)."""
    if not policies:
        return (
            "I could not find specific evidence in the IT policy documents for your question. "
            "Please contact the IT Helpdesk directly for further assistance."
        )

    snippets = []
    for name, content in policies:
        lines = [
            line.strip().lstrip("- ").strip()
            for line in content.splitlines()
            if line.strip().startswith("-")
        ]
        if lines:
            snippets.append(f"From {name}: {lines[0]}")

    summary = " ".join(snippets) if snippets else "Relevant policy documents were found."
    return f"Based on our fictional IT policies: {summary}"
