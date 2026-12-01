import pytest

from paper_ids import arxiv_key, get_paper_id, normalize_arxiv_id


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("2301.12345", "2301.12345"),
        ("2301.12345v2", "2301.12345"),
        ("2301.12345v12", "2301.12345"),
        ("2301.12345V2", "2301.12345"),
        ("1706.03762", "1706.03762"),
        ("  2301.12345v1 ", "2301.12345"),
        ("arXiv:2301.12345v3", "2301.12345"),
        ("http://arxiv.org/abs/2301.12345v2", "2301.12345"),
        ("https://arxiv.org/pdf/2301.12345v2", "2301.12345"),
        ("https://arxiv.org/pdf/2301.12345v2.pdf", "2301.12345"),
        ("https://export.arxiv.org/abs/2301.12345", "2301.12345"),
        # Old-style ids keep their archive so different archives don't collide.
        ("cs/0112017v1", "cs/0112017"),
        ("hep-th/9901001", "hep-th/9901001"),
        ("http://arxiv.org/abs/math.AG/0601001v2", "math.ag/0601001"),
    ],
)
def test_normalize_arxiv_id(raw, expected):
    assert normalize_arxiv_id(raw) == expected


@pytest.mark.parametrize("raw", [None, "", "   "])
def test_normalize_arxiv_id_empty(raw):
    assert normalize_arxiv_id(raw) is None


def test_arxiv_key_prefers_arxiv_id():
    paper = {"arxiv_id": "2301.12345v2", "doi": "10.48550/arXiv.9999.99999"}
    assert arxiv_key(paper) == "2301.12345"


def test_arxiv_key_from_arxiv_datacite_doi():
    assert arxiv_key({"doi": "10.48550/arXiv.2301.12345"}) == "2301.12345"
    assert arxiv_key({"arxiv_id": None, "doi": "10.48550/ARXIV.2301.12345"}) == "2301.12345"


def test_arxiv_key_none_for_other_dois():
    assert arxiv_key({"doi": "10.1038/nature14539"}) is None
    assert arxiv_key({"title": "No ids"}) is None


# get_paper_id stems name files on disk; these pin them so existing reviews resume.
@pytest.mark.parametrize(
    ("paper", "stem"),
    [
        ({"doi": "10.1038/nature14539", "arxiv_id": "1706.03762v5"}, "10.1038_nature14539"),
        ({"arxiv_id": "2301.12345v2"}, "arxiv_2301.12345v2"),
        ({"arxiv_id": "http://arxiv.org/abs/2301.12345v2"}, "arxiv_2301.12345v2"),
        ({"post_id": "abc123"}, "lw_abc123"),
        ({"paperId": "deadbeef"}, "s2_deadbeef"),
        ({"title": 'A: "Title" / with? chars'}, "A_Title_with_chars"),
        ({}, "unknown"),
    ],
)
def test_get_paper_id(paper, stem):
    assert get_paper_id(paper) == stem
