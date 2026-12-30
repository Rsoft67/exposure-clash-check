from check import accumulate, clean, close, cost, read, to_confirm, unit_doubts

def test_cost_of_a_layer():
    t = dict(attachment=10, limit=30, share=.25)
    assert [cost(x, t) for x in (5, 20, 100)] == [0, 2.5, 7.5]

def test_same_company_written_differently():
    assert clean("Example Chemicals, Inc.") == clean("EXAMPLE CHEMICALS INCORPORATED")

def test_two_funds_are_never_one():
    assert not close("SAMPLE BRIDGE FUND II", "SAMPLE BRIDGE FUND III")

def test_example():
    T, L = read("treaties_example.csv", "lines_example.csv"); tot = accumulate(L, T)
    assert tot[("EXAMPLE CHEMICALS", "US")] == 7.5 + 5 + 6
    (g, c, v), = to_confirm(tot, 20)
    assert set(g) == {"EXAMPLE CHEMICALS", "EXAMPLE CHEMCALS"} and v == 26
    assert [l["insured"] for l in unit_doubts(L, T)] == ["Demo Rail Ltd"]
