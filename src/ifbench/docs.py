"""The search_docs tool: BM25 over the docstrings of the exposed API surface.

Familiar and obfuscated conditions index the same entries; the obfuscated index
holds the renamed text. So the documentation content is held constant and only
the names differ.
"""
from __future__ import annotations

import functools
import math
import re
from collections import Counter

from .obfuscation import DocEntry, for_library


def _tokens(text: str) -> list[str]:
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)  # split camelCase
    return [t for t in re.split(r"[^A-Za-z0-9]+", text.lower()) if len(t) > 1]


class DocIndex:
    def __init__(self, entries: list[DocEntry], k1: float = 1.5, b: float = 0.75):
        self.entries = entries
        self.k1, self.b = k1, b
        self.docs = []
        for e in entries:
            # Name tokens are repeated so that a name match outranks a passing mention.
            toks = _tokens(e.name) * 3 + _tokens(e.signature) + _tokens(e.doc)
            self.docs.append(Counter(toks))
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avgdl = sum(self.lengths) / max(len(self.lengths), 1)
        df = Counter(t for d in self.docs for t in d)
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def search(self, query: str, k: int = 3) -> list[tuple[float, DocEntry]]:
        q = _tokens(query)
        exact = query.strip()
        scores = []
        for i, d in enumerate(self.docs):
            s = 0.0
            for t in q:
                if t in d:
                    tf = d[t]
                    s += self.idf[t] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avgdl))
            name = self.entries[i].name
            if exact and (name == exact or name.endswith("." + exact)):
                s += 100.0
            scores.append((s, i))
        scores.sort(key=lambda x: -x[0])
        return [(s, self.entries[i]) for s, i in scores[:k] if s > 0]

    def render(self, query: str, k: int = 3, max_chars_per_entry: int = 900) -> str:
        hits = self.search(query, k)
        if not hits:
            return f"No documentation found for {query!r}. Try other words."
        parts = []
        for _, e in hits:
            doc = e.doc if len(e.doc) <= max_chars_per_entry else e.doc[:max_chars_per_entry] + " ..."
            parts.append(f"## {e.name}  [{e.kind}]\n{e.signature}\n{doc}".strip())
        return "\n\n".join(parts)


@functools.lru_cache(maxsize=None)
def index_for(library: str, obfuscated: bool) -> DocIndex:
    return DocIndex(for_library(library).doc_entries(obfuscated))
