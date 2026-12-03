import pytest

from pipeline.clean import clean_text


def test_collapses_whitespace():
    assert clean_text("one \n\t two   three") == "one two three"

def test_removes_surrounding_whitespace():
    assert clean_text("  Course notes  ") ==  "Course notes"

def test_normalizes_unicode():
    assert clean_text("ＣＳ４１０") =="CS410"

def test_empty_text_return_empty_string():
    assert clean_text(" \n\t ") == ""

def test_rejects_non_string_input():
    with pytest.raises(TypeError, match="string"):
        clean_text(None)
