"""Vector search in LanceDB - shared by the chat agent and the letter agent (DRY)."""

import lancedb
from backend.constants import BASE_URL_1177, TABLE_NAME, TOP_K, VECTOR_DATABASE_PATH
from urllib.parse import quote
from dataclasses import dataclass, field
from pydantic_ai import RunContext
from functools import lru_cache



class KnowledgeBaseMissingError(RuntimeError):
    pass


# --- page url -> section link ---
@dataclass
class RagDeps:
    section_links: dict[str, str] = field(default_factory=dict)
    # --- Added on 261130 to help reduce token costs, avoids resending same chunk twice
    sent_chunks: set[str] = field(default_factory=set)  


# --- Failures are not cached, does not break ---
@lru_cache(maxsize=1)
def get_table():
    try:
        return lancedb.connect(uri=VECTOR_DATABASE_PATH).open_table(TABLE_NAME)
    except (ValueError, FileNotFoundError) as error:
        raise KnowledgeBaseMissingError(
            "The knowledge base is empty - run scrape.py and ingestion.py first"
        ) from error


def search_chunks(query: str, k: int = TOP_K) -> list[dict]:
    return (
        get_table()
        .search(query)
        .distance_type("cosine")
        .select(["url", "title", "section", "text", "_distance"])
        .limit(k)
        .to_list()
    )


# --- Find the trick on https://web.dev/articles/text-fragments ---
def direct_to_section_link(url: str, section: str, title: str) -> str:
    if section == title:  # intro chunk: no heading to jump to
        return url
    text = quote(section, safe="").replace(
        "-", "%2D"
    )  # "," "&" "-" have special meaning
    return f"{url}#:~:text={text}"


def retrieve_chunks(ctx: RunContext[RagDeps], query: str) -> str:
    """Search the 1177 knowledge base and return the most relevant texts with url, title and section.

    Args:
        query: a short search query in Swedish
    """
    hits = search_chunks(query)
    if not hits:                                                          
        return "Inga träffar."
    
# --- added 261130 Skip chunks already sent ---
    hits = [h for h in hits if h["text"] not in ctx.deps.sent_chunks]
    if not hits:
        return "Inga nya träffar. Svara utifrån texterna du redan har."
    ctx.deps.sent_chunks.update(h["text"] for h in hits)


    for h in hits:
        ctx.deps.section_links.setdefault(
            h["url"].rstrip("/"),
            direct_to_section_link(h["url"], h["section"], h["title"]),
        )
    return "\n\n---\n\n".join(
        f"URL: {h['url']}\nTitel: {h['title']}\nAvsnitt: {h['section']}\nText: {h['text']}"
        for h in hits
    )


def only_1177_sources(sources: list[str]) -> list[str]:
    """Keep only links to www.1177.se (guards against made-up links), without duplicates."""
    return list(dict.fromkeys(s for s in sources if s.startswith(BASE_URL_1177)))

def add_section_links(sources: list[str], deps: RagDeps) -> list[str]:         
    """Keep only 1177 links and swap each page url for the link to its section."""
    return [deps.section_links.get(url.rstrip("/"), url) for url in only_1177_sources(sources)]