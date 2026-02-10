from src.normalization import resolve_county


def test_resolve_s_clara_to_santa_clara():
    canonical, tax_rate = resolve_county("S. Clara")
    assert canonical == "Santa Clara"
    assert tax_rate == 0.012


