from text2paperback.curly import straight_quotes_to_curly


def test_double_quotes() -> None:
    assert straight_quotes_to_curly('He said "hello" to me.') == "He said \u201chello\u201d to me."


def test_url_unchanged() -> None:
    url = 'See https://example.com/path?a="1" for more.'
    assert straight_quotes_to_curly(url) == url


def test_contraction() -> None:
    assert "\u2019" in straight_quotes_to_curly("It isn't so.")


if __name__ == "__main__":
    test_double_quotes()
    test_url_unchanged()
    test_contraction()
    print("ok")