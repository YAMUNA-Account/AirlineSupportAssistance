
from langchain.agents import create_agent
from langchain_groq import ChatGroq

from backend.core.config import GROQ_API_KEY, GROQ_MODEL
from ai.prompt import AGENT_SYSTEM_PROMPT
from ai.tools import create_policy_search_tool


def create_airline_support_agent(retriever):

    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is missing from .env")

    llm = ChatGroq(
        model=GROQ_MODEL,
        api_key=GROQ_API_KEY,
        temperature=0.1,
        max_tokens=1024,
    )

    policy_tool = create_policy_search_tool(retriever)

    agent = create_agent(
        model=llm,
        tools=[policy_tool],
        system_prompt=AGENT_SYSTEM_PROMPT,
    )

    return agent
