from src.common.chunking import split_text


def test_short_text_is_one_chunk():
    assert split_text("Reset your password from the login page.") == ["Reset your password from the login page."]


def test_paragraphs_are_kept_whole_up_to_the_size():
    text = "a" * 300 + "\n\n" + "b" * 300
    assert split_text(text, size=500) == ["a" * 300, "b" * 300]


def test_empty_text_has_no_chunk():
    assert split_text("") == [] and split_text(None) == []
