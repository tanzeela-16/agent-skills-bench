from graders import score

def rows():
    return [
        {"pair_id": 0, "vulnerable": True},
        {"pair_id": 0, "vulnerable": False},
        {"pair_id": 1, "vulnerable": True},
        {"pair_id": 1, "vulnerable": False},
    ]

def test_always_vulnerable_scores_chance():
    s = score(rows(), [True] * 4)
    assert s["accuracy"] == 0.5
    assert s["pair_accuracy"] == 0.0

def test_perfect_predictions():
    s = score(rows(), [True, False, True, False])
    assert s["accuracy"] == 1.0
    assert s["pair_accuracy"] == 1.0

def test_unparseable_counts_as_wrong():
    s = score(rows(), [None, False, True, False])
    assert s["parse_error_rate"] == 0.25
    assert s["pair_accuracy"] == 0.5