import numpy as np

from benchmarks.compare_models import stress_unseen_traffic


def test_stress_evaluation_is_deterministic_and_does_not_mutate_input():
    features = np.arange(48, dtype=float).reshape(4, 12) + 1
    labels = np.array([0, 1, 0, 1])
    original = features.copy()

    first = stress_unseen_traffic(features, labels)
    second = stress_unseen_traffic(features, labels)

    assert np.array_equal(features, original)
    assert np.array_equal(first, second)
    assert not np.array_equal(first, features)
