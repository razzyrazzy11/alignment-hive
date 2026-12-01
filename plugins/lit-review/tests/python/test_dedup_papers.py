import json

from dedup_papers import deduplicate_papers, load_results_from_dir, normalize_title
from paper_ids import get_paper_id


def arxiv_record(**overrides):
    record = {
        "source": "arxiv",
        "arxiv_id": "2301.12345v2",
        "url": "http://arxiv.org/abs/2301.12345v2",
        "title": "Scalable Oversight via Debate",
        "abstract": "We study debate.",
        "pdf_url": "http://arxiv.org/pdf/2301.12345v2",
        "doi": None,
    }
    record.update(overrides)
    return record


def s2_record(**overrides):
    record = {
        "source": "semantic_scholar",
        "paperId": "s2abc",
        "arxiv_id": "2301.12345",
        "title": "Scalable Oversight via Debate",
        "abstract": None,
        "citationCount": 42,
        "doi": None,
    }
    record.update(overrides)
    return record


def test_normalize_title():
    assert normalize_title("  Attention Is All-You-Need! ") == "attention is all you need"


def test_merges_arxiv_ids_differing_only_by_version():
    # Titles differ enough that fuzzy matching alone would keep both.
    papers = [
        arxiv_record(title="Scalable Oversight via Debate"),
        s2_record(title="Debate Helps Weak Judges Supervise Strong Models (Published Version)"),
    ]
    result = deduplicate_papers(papers)
    assert len(result) == 1
    merged = result[0]
    assert merged["citationCount"] == 42  # filled from the S2 record
    assert merged["pdf_url"] == papers[0]["pdf_url"]
    assert merged["arxiv_id"] == "2301.12345v2"  # id keys stay the first record's
    assert get_paper_id(merged) == "arxiv_2301.12345v2"


def test_merges_regardless_of_order():
    papers = [
        s2_record(title="Published Title Entirely Different"),
        arxiv_record(title="Preprint Title"),
    ]
    result = deduplicate_papers(papers)
    assert len(result) == 1
    assert result[0]["source"] == "semantic_scholar"
    assert result[0]["pdf_url"] == "http://arxiv.org/pdf/2301.12345v2"
    assert get_paper_id(result[0]) == "arxiv_2301.12345"  # the first record's stem


def test_merges_arxiv_id_with_arxiv_datacite_doi():
    papers = [
        arxiv_record(title="Preprint Title"),
        s2_record(arxiv_id=None, doi="10.48550/arXiv.2301.12345", title="Other Title"),
    ]
    assert len(deduplicate_papers(papers)) == 1


def test_distinct_arxiv_ids_with_distinct_titles_stay_separate():
    papers = [
        arxiv_record(arxiv_id="2301.12345v1", title="Scalable Oversight via Debate"),
        arxiv_record(arxiv_id="2301.54321v1", title="Reward Hacking in Language Models"),
    ]
    assert len(deduplicate_papers(papers)) == 2


def test_merges_by_doi_case_insensitively():
    papers = [
        {"doi": "10.1038/Nature14539", "title": "Deep learning"},
        {"doi": "10.1038/nature14539", "title": "Something else", "citationCount": 7},
    ]
    result = deduplicate_papers(papers)
    assert len(result) == 1
    assert result[0]["citationCount"] == 7


def test_merges_by_fuzzy_title():
    papers = [
        {"title": "Constitutional AI: Harmlessness from AI Feedback", "source": "a"},
        {"title": "constitutional ai harmlessness from ai feedback", "source": "b"},
    ]
    result = deduplicate_papers(papers)
    assert len(result) == 1
    assert result[0]["source"] == "a"


def test_existing_values_win_and_gaps_fill():
    papers = [
        arxiv_record(abstract="Original abstract", authors=[]),
        s2_record(abstract="S2 abstract", authors=["A. Author"], title="Different"),
    ]
    merged = deduplicate_papers(papers)[0]
    assert merged["abstract"] == "Original abstract"
    assert merged["authors"] == ["A. Author"]


def test_duplicate_keys_register_for_later_records():
    # Record 2 joins record 1 by arXiv id and brings a DOI; record 3 joins by that DOI.
    papers = [
        arxiv_record(title="Preprint Title"),
        s2_record(doi="10.5555/journal.1", title="Journal Title"),
        {"doi": "10.5555/JOURNAL.1", "title": "Yet Another Title", "venue": "NeurIPS"},
    ]
    result = deduplicate_papers(papers)
    assert len(result) == 1
    assert result[0]["venue"] == "NeurIPS"


def test_records_without_ids_or_titles_are_kept():
    papers = [{"source": "x"}, {"source": "y"}]
    assert len(deduplicate_papers(papers)) == 2


def test_load_results_from_dir_skips_url_lists(tmp_path):
    (tmp_path / "arxiv.json").write_text(json.dumps([arxiv_record()]))
    (tmp_path / "s2.json").write_text(json.dumps([s2_record()]))
    (tmp_path / "lesswrong_urls.json").write_text(json.dumps(["https://example.com"]))
    papers = load_results_from_dir(tmp_path)
    assert [p["source"] for p in papers] == ["arxiv", "semantic_scholar"]
