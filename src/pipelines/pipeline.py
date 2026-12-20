from agents.agents import (
    build_reader_agent,
    build_search_agent,
    critic_agent,
    search_agent,
    scrapper_agent,
    writer_agent
)



def research_pipeline(query: str):
    query = query.strip()
    state = {}
    
    # step 1 - search agent working
    print("\n"+"="*50)
    print("step 1 - Search agent is working ...")
    print("="*50)
    
    search_input = f"find recent, reliable detailed information about: {query}"
    search_result = search_agent(search_input)
    state["search_results"] = search_result

    print(f"\n search results: {state["search_results"]}")
    
    
    # step 2 - reader agent working
    print("\n"+"="*50)
    print("step 2 - Research agent is working ...")
    print("="*50)
    
    reader_input = (
        f"Based on the following search results about {query}," 
        "pick the most relevant Url and scrape it for deeper content.\n\n"
        f"search results: \n {state["search_results"]}"
    )
    reader_result = scrapper_agent(reader_input)

    state["scrapped_content"] = reader_result
    print(f"\n scrapped content: \n {state['scrapped_content']}")
    
    
    # step 3 - writer chain 
    print("\n"+"="*50)
    print("step 3 - Writer is drafting the report ...")
    print("="*50)
    
    research_combined = (
        f"search_results: \n {state["search_results"]}\n\n"
        f"scrapped_content: \n {state["scrapped_content"]}"
    )
    
    state["report"] = writer_agent(
        topic=query,
        research=research_combined
    )
    print(f"\n final report: \n {state["report"]}")
    
    
    # step 4 - critic chain 
    print("\n"+"="*50)
    print("step 4 - Critic is reviewing the report ...")
    print("="*50)
    state["feedback"] = critic_agent(
        report=state["report"]
    )
    print(f"\n critic report:\n {state['feedback']}")
    return state["search_results"]