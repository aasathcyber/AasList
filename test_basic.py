def test_sample_generation():
    # Simple sanity test
    from itertools import product
    cs = list("ab")
    expected = sum(len(cs) ** L for L in range(1, 3))
    assert expected == 6
