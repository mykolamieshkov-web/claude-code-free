from backend.agent.context_manager import RepositoryContext
from backend.agent.planner import SYSTEM_PROMPT
from backend.llm.openrouter import chat


def ask_repository(
    question: str,
    context: RepositoryContext,
    model: str | None = None,
) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                f"Question:\n{question}\n\n"
                f"Repository context:\n{context.render()}"
            ),
        },
    ]
    return chat(messages, model=model)
