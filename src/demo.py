from agents.agents import search_agent, scrapper_agent


y = search_agent("forex trading")
print("="*50)
print(y)
print("="*50)


input = f"Based on the following search results about forex trading, pick the most relevant Url and scrape it for deeper content. If you encounter an error from a url, use the next most relevant one. \n\n search results: {y}"

x = scrapper_agent(input)
print()
print("="*50)
print(x)
print("="*50)