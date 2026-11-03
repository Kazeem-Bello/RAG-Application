from langchain_openai import ChatOpenAI
from core.config import settings
from llm.ingestion import Ingestion
from llm.retriever import Retriever
from pathlib import Path
from typing import List
from langchain_core.messages import HumanMessage, AIMessage
from llm.prompts import llm_prompt, contextualize_prompt



llm = ChatOpenAI(
    model="gpt-5.4-mini",
    api_key=settings.OPENAI_API_KEY,
)





absolute_path = Path(__file__).resolve().parents[1]

class RAGPipeline:
    def __init__(self):
        self.chat_history = []
        
    def start_ingestion(self):
        try: 
            documents = []
            for file_path in settings.file_path:
                ingestion = Ingestion(file_path=f"{absolute_path}/{file_path}")
                if Path(file_path).suffix == ".pdf":
                    pages = ingestion.load_pdf_file()
                    chunks = ingestion.chunking(pages)
                    documents.extend(chunks)
                if Path(file_path).suffix == ".json":
                    chunks = ingestion.load_json_file()
                    documents.extend(chunks)
            
            vector_store = ingestion.save_to_vector_store(documents)
            return vector_store
        except Exception as e:
            raise RuntimeError(f"Error ingestion data: {str(e)}") from e
        
    def start_retriever(self, query: str):
         try:
             retriever = Retriever(query)
             retrieved_context = retriever.similarity_search()
             context = "\n\n".join(f"Page Content: {context.page_content}\n File Location: {context.metadata['source']}" for context in retrieved_context)
             return context
         except Exception as e:
             raise RuntimeError(f"Error retrieving context from the vector database: {str(e)}") from e
    
    def query_chatbot(self, query: str):
        try:
            search_query = query
            if self.chat_history:
                contextualize_chain = contextualize_prompt | llm
                rewritten = contextualize_chain.invoke({
                    "query": search_query,
                    "chat_history": self.chat_history       
                })
                search_query = str(rewritten.content)
                
            context = self.start_retriever(search_query)
            llm_chain = llm_prompt | llm
            response = llm_chain.invoke({
                "query": query,
                "context": context,
                "chat_history": self.chat_history
            })
            self.chat_history.extend([
                HumanMessage(content=query),
                AIMessage(content=response.content)
            ])  
            return response.content
        except Exception as e:
            raise RuntimeError(f"Error generating response: {str(e)}") from e 
                