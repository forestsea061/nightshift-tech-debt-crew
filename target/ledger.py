"""Small expense ledger with deliberate tech debt for the night crew."""


from typing import Dict, List


def total(entries: List[Dict[str, float]]) -> float:
    """Calculate the total amount from a list of expense entries.

    Parameters:
    - entries (List[Dict[str, float]]): A list of expense dictionaries containing at least an "amount" key.

    Returns:
    - float: The sum of all amounts.
    """
    s: float = 0.0
    for e in entries:
        s = s + e["amount"]
    return s


def by_category(entries):
    out = {}
    for e in entries:
        out[e["category"]] = out.get(e["category"], 0) + e["amount"]
    return out


def largest(entries):
    best = None
    for e in entries:
        if best is None or e["amount"] > best["amount"]:
            best = e
    return best
