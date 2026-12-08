"""Baseline: same model, simple system prompt, no tools, no retrieval, no loop."""
from app.llm import chat

SYSTEM = "Sən Azərbaycan Texniki Universitetinin (AzTU) tələbələrinə qaydalar barədə kömək edən köməkçisən. Azərbaycan dilində qısa cavab ver."


def run(question):
    msg = chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}], tag="baseline")
    return {"answer": msg.content, "kind": "answer", "steps": []}
