"""The three agent tools + their OpenAI tool schemas."""
from app import index

_state = {}


def use_index(include_test=False):
    _state["chunks"], _state["bm25"] = index.load(include_test)


def _ix():
    if "bm25" not in _state:
        use_index()
    return _state["chunks"], _state["bm25"]


def search_rules(query: str, k: int = 5) -> list[dict]:
    """Search the official AzTU documents. Returns top-k articles with doc + article number."""
    chunks, bm25 = _ix()
    scores = bm25.get_scores(index.tokenize(query))
    top = sorted(range(len(chunks)), key=lambda i: -scores[i])[:k]
    return [{"doc": chunks[i]["doc"], "article": chunks[i]["article"], "text": chunks[i]["text"]}
            for i in top if scores[i] > 0]


def get_article(doc: str, article: str) -> list[dict]:
    """Full text of one article plus its previous and next article in the same document."""
    chunks, _ = _ix()
    same = [c for c in chunks if c["doc"] == doc]
    for i, c in enumerate(same):
        if c["article"] == article.rstrip("."):
            return [{"doc": x["doc"], "article": x["article"], "text": x["text"]} for x in same[max(0, i - 1):i + 2]]
    return []


def ask_clarification(question: str) -> str:
    """Ask the student a clarifying question instead of guessing. Ends the conversation turn."""
    return question


def _schema(name, desc, props, required):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": props, "required": required}}}


SCHEMAS = {
    "search_rules": _schema("search_rules", "AzTU rəsmi sənədlərində axtarış (BM25). Bəndləri sənəd adı və bənd nömrəsi ilə qaytarır.",
                            {"query": {"type": "string"}, "k": {"type": "integer", "default": 5}}, ["query"]),
    "get_article": _schema("get_article", "Bəndin tam mətni və qonşu bəndlər.",
                           {"doc": {"type": "string"}, "article": {"type": "string", "description": "məs. 3.2.23"}}, ["doc", "article"]),
    "ask_clarification": _schema("ask_clarification", "Sual qeyri-müəyyəndirsə (bakalavr/magistr, əyani/qiyabi, tam/qismən iş yükü), tələbəyə dəqiqləşdirici sual ver.",
                                 {"question": {"type": "string"}}, ["question"]),
}
FUNCS = {"search_rules": search_rules, "get_article": get_article, "ask_clarification": ask_clarification}
