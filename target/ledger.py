"""Small expense ledger with deliberate tech debt for the night crew."""


def total(entries: list[dict[str, float]]) -> float:
    """Calculate the total amount from a list of ledger entries.

    Args:
        entries: A list of dictionaries, each containing an 'amount' key with a numeric value.

    Returns:
        The sum of all amounts as a float.
    """
    s = 0.0
    for e in entries:
        s = s + e["amount"]
    return s


def by_category(entries: list[dict[str, float | str]]) -> dict[str, float]:
    """Group and sum ledger entry amounts by their category.

    Args:
        entries: A list of dictionaries, each containing 'category' (str) and 'amount' (float/numeric) keys.

    Returns:
        A dictionary mapping each category to the sum of its amounts.
    """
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


def top_categories(entries: list[dict[str, float | str]], n: int) -> list[tuple[str, float]]:
    """Return top N categories sorted by total amount descending.

    Args:
        entries: A list of ledger entries.
        n: Number of top categories to return.

    Returns:
        A list of (category, total_amount) tuples.
    """
    cat_totals = by_category(entries)
    sorted_cats = sorted(cat_totals.items(), key=lambda x: x[1], reverse=True)
    return sorted_cats[:n]

