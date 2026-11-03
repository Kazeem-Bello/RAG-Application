from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


llm_prompt = ChatPromptTemplate.from_messages([
    (
        "system", """Your are an AI assistance who answer query based on the provided context retrieved from a database along with page contents
                        and source of the content, If the query cannot be answer from the provided context, say: "I do not have the knowledge to answer your question.
                        You should only answer the user based on the following context.
                        Context: {context}"""
    ),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{query}")
])


contextualize_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """Rewrite the latest user question as a standalone question using the conversation history.

        Do not answer the question. Only return the rewritten question.
        If the question is already standalone, return it unchanged."""
    ),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{query}"),
])