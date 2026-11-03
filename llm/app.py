from llm.model import RAGPipeline


file_paths = [
    "files/City_Insider_Guide.pdf",
    "files/GrandStay_Amenities_Guide.pdf",
    "files/GrandStay_Policies_Handbook.pdf",
    "files/GrandStay_Staff_SOP.pdf",
    "files/grandstay_hotel_knowledge_base.json"
]


# RAGPipeline(file_paths).start_ingestion()
rag_pipeline = RAGPipeline()

while True:
    query = input("Enter your query here: ")
    if query.strip().lower() in ["exit", "stop"]:
        break
    response = rag_pipeline.query_chatbot(query)
    print(f"User🗣️: {query}\n")
    print(f"Model😍: {response}\n")
    print("===" * 30)
    