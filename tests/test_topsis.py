from algorithms.topsis import topsis

def test_topsis_returns_ordered_scores():
    scores = topsis([[1, 0], [0, 1], [0.8, 0.8]], [0.5, 0.5], [True, True])
    assert len(scores) == 3
    assert all(0 <= x <= 1 for x in scores)
