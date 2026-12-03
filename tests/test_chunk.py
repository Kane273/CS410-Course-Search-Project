import pytest

from pipeline.chunk import chunk_text


def test_short_text_produces_one_chunk():
    assert list(chunk_text("one two three", chunk_size=5, overlap=0)) == ["one two three"]

def test_splits_text_at_chunk_size():
    assert list(chunk_text("one two three four", chunk_size=2, overlap=0)) == ["one two", "three four",]

def test_chunks_contain_requested_overlap():
    assert list(chunk_text("one two three four five", chunk_size=3, overlap=1)) == ["one two three", "three four five",]


def test_empty_text_produces_no_chunks():
    assert list(chunk_text("", chunk_size = 3, overlap=0)) == []


@pytest.mark.parametrize(("chunk_size", "overlap"),
      [
          (0, 0),
          (-1, 0),
          (3, -1),
          (3, 3), 
          (3, 4),
      ],
)
def test_rejects_invalid_chunk_configuration(chunk_size, overlap):
    with pytest.raises(ValueError):
       list(chunk_text("one two", chunk_size, overlap))