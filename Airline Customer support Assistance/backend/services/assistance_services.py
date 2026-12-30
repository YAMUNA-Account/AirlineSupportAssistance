
from functools import lru_cache

from ai.agent import create_airline_support_agent
from ai.rag.embedding import get_embedding_model
from ai.rag.vector import load_vector_store
from ai.rag.retriver import get_retriever


@lru_cache(maxsize=1)
def get_support_agent():
    """
    Initialize the embedding model, load the existing vector store,
    create a retriever and initialize the AI agent.
    """

    embedding_model = get_embedding_model()

    vector_store = load_vector_store(embedding_model)

    retriever = get_retriever(
        vector_store=vector_store,
        top_k=5
    )

    agent = create_airline_support_agent(retriever)

    return agent


def get_assistant_response(question: str) -> str:
    """
    Process a customer question using the airline support agent.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    agent = get_support_agent()

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question.strip()
                }
            ]
        }
    )

    messages = result.get("messages", [])

    if not messages:
        raise RuntimeError("The AI agent returned no response.")

    response = messages[-1].content

    if isinstance(response, str):
        return response

    if isinstance(response, list):
        return "\n".join(
            block["text"]
            for block in response
            if isinstance(block, dict) and block.get("type") == "text"
        )

    return str(response)
