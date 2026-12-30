
from langchain_core.tools import tool

from ai.rag.retriver import (
    retrieve_relevant_documents,
    format_retrieved_documents,
)


def create_policy_search_tool(retriever):

    @tool
    def search_airline_policies(query: str) -> str:
        """
        Search the airline policy knowledge base for relevant
        information about Star Alliance and member airline policies.

        Use this tool whenever a customer asks a policy-related
        question. The answer must be based on the retrieved documents.
        """

        if not query.strip():
            return "Please provide a policy-related question."

        documents = retrieve_relevant_documents(
            retriever=retriever,
            query=query
        )

        if not documents:
            return "No relevant policy information was found."

        return format_retrieved_documents(documents)

    return search_airline_policies
