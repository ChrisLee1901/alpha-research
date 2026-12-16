from vnalpha.research.stats import bh_reject


def test_bh_known_case():
    assert bh_reject([0.001, 0.02, 0.03, 0.2], q=0.10).tolist() == [True, True, True, False]
