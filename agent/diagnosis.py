def diagnose(matched_labels):
    """Decide whether the evidence supports exactly one misconception.

    - no match       -> unsure (nothing known explains the answer)
    - several match  -> unsure (we can't tell which one it is)
    - exactly one    -> diagnosed
    """
    labels = list(dict.fromkeys(matched_labels))

    if not labels:
        return {
            "status": "unsure",
            "reason": "no_match",
            "misconception": None,
            "candidates": [],
        }

    if len(labels) > 1:
        return {
            "status": "unsure",
            "reason": "ambiguous",
            "misconception": None,
            "candidates": labels,
        }

    return {
        "status": "diagnosed",
        "reason": "single_match",
        "misconception": labels[0],
        "candidates": labels,
    }
