"""Prompt templates for RAG."""

# Default QA prompt template from the notebook
DEFAULT_QA_PROMPT_TEMPLATE = """Context information is below.
---------------------
{context}
---------------------

Given the context information above I want you
to think step by step to answer the query in a
crisp manner, incase case you don't know the
answer say 'I don't know!'

---------------------
Query: {query}
---------------------
Answer: """


def format_qa_prompt(query: str, context: str) -> str:
    """Format the QA prompt with query and context.

    Args:
        query: User query
        context: Retrieved context

    Returns:
        str: Formatted prompt
    """
    return DEFAULT_QA_PROMPT_TEMPLATE.format(
        query=query,
        context=context
    )
