"""Rank fictional public notices and return a dated, exact excerpt or hold."""

from dataclasses import dataclass
from datetime import date
from math import log
import re


@dataclass(frozen=True)
class Notice:
    reference: str
    topic: str
    published: date
    effective: date
    text: str
    approved: bool = True


NOTICES = (
    Notice("A/1", "market", date(2024, 3, 1), date(2024, 3, 8),
           "The produce market closes at 16:00 on weekdays."),
    Notice("A/2", "market", date(2024, 4, 2), date(2024, 4, 15),
           "The produce market closes at 18:00 on weekdays."),
    Notice("A/3", "market", date(2024, 4, 10), date(2024, 5, 1),
           "The produce market closes at 20:00 on weekdays.", approved=False),
    Notice("B/1", "transport", date(2024, 2, 1), date(2024, 2, 3),
           "The collection bus departs at 16:00 from the market gate."),
)


def tokens(text: str) -> list[str]:
    stop = {"the", "and", "at", "on", "a", "is", "when", "does", "from"}
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in stop]


def retrieve(question: str, as_of: date, notices=NOTICES) -> dict:
    """Each topic is one notice series. An amendment replaces its full text."""
    query = set(tokens(question))
    eligible = [n for n in notices if n.approved and max(n.published, n.effective) <= as_of]
    latest = {}
    for n in eligible:
        latest[n.topic] = max(latest.get(n.topic, date.min), n.effective)
    active = [n for n in eligible if latest[n.topic] == n.effective]
    if not active or not query:
        return {"hold": "No active notice or no searchable terms"}
    docs = [tokens(n.text) for n in active]
    mean_length = sum(map(len, docs)) / len(docs) or 1
    idf = {w: log((len(docs) + 1) / (sum(w in d for d in docs) + 0.5)) for w in query}

    def score(doc):
        # BM25 with k1=1.2 and b=0.75. Require two distinct matched terms.
        if len(query.intersection(doc)) < 2:
            return 0.0
        norm = 1.2 * (0.25 + 0.75 * len(doc) / mean_length)
        return sum(idf[w] * doc.count(w) * 2.2 / (doc.count(w) + norm)
                   for w in sorted(query))

    scores = list(map(score, docs))
    best = max(scores)
    if best == 0:
        return {"hold": "Insufficient overlap"}
    hits = [n for n, s in zip(active, scores) if abs(best - s) < 1e-10]
    if len(hits) != 1 or sum(n.topic == hits[0].topic for n in active) > 1:
        return {"hold": "Ambiguous source or conflicting versions"}
    hit = hits[0]
    return {"source": hit.reference, "effective": hit.effective.isoformat(), "quote": hit.text}


if __name__ == "__main__":
    import argparse
    import json
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--as-of", type=date.fromisoformat, default=date(2024, 5, 10))
    p.add_argument("--query", default="When does the produce market close?")
    args = p.parse_args()
    print(json.dumps(retrieve(args.query, args.as_of), indent=2))
