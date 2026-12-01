"""Paper identity helpers: the file-stem rule shared by process_papers_pipeline.py and
generate_catalog.py, and the arXiv id normalization dedup_papers.py matches on.

These scripts are run with `uv run <path>`, which puts this directory on sys.path.
"""

import re


def sanitize_filename(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*]', "", name)
    name = re.sub(r"\s+", "_", name)
    return name[:100]


def get_paper_id(paper: dict) -> str:
    if paper.get("doi"):
        return sanitize_filename(paper["doi"].replace("/", "_"))
    if paper.get("arxiv_id"):
        # Older result files stored the entry URL; keep their stems stable.
        return sanitize_filename(f"arxiv_{paper['arxiv_id'].split('/')[-1]}")
    if paper.get("post_id"):
        return sanitize_filename(f"lw_{paper['post_id']}")
    if paper.get("paperId"):
        return sanitize_filename(f"s2_{paper['paperId']}")
    return sanitize_filename(paper.get("title", "unknown")[:50])


def legacy_forum_stem(post: dict) -> str:
    """Stem the pipeline used for LW/AF posts before get_paper_id covered them
    (slugified title). Kept so existing review folders resume cleanly."""
    text = (post.get("title") or "untitled").lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"[-\s]+", "-", text).strip("-")[:80]


# DataCite DOIs arXiv mints for every preprint, e.g. 10.48550/arXiv.2301.12345.
ARXIV_DOI_PREFIX = "10.48550/arxiv."


def normalize_arxiv_id(raw: str | None) -> str | None:
    """Canonical arXiv id for matching, or None. Drops an abs/pdf URL or "arXiv:" prefix
    and the version suffix, and lowercases, so the arXiv API's "2301.12345v2" and
    Semantic Scholar's "2301.12345" compare equal. Old-style ids keep their archive:
    "cs/0112017v1" -> "cs/0112017". Not used for file stems, which keep the version."""
    if not raw:
        return None
    arxiv_id = raw.strip().lower()
    arxiv_id = re.sub(r"^https?://(?:www\.|export\.)?arxiv\.org/(?:abs|pdf)/", "", arxiv_id)
    arxiv_id = arxiv_id.removeprefix("arxiv:").removesuffix(".pdf")
    arxiv_id = re.sub(r"v\d+$", "", arxiv_id)
    return arxiv_id or None


def arxiv_key(paper: dict) -> str | None:
    """The paper's normalized arXiv id, from arxiv_id or else an arXiv DataCite DOI."""
    if key := normalize_arxiv_id(paper.get("arxiv_id")):
        return key
    doi = (paper.get("doi") or "").strip().lower()
    if doi.startswith(ARXIV_DOI_PREFIX):
        return normalize_arxiv_id(doi[len(ARXIV_DOI_PREFIX):])
    return None
