from langchain.tools import tool
from tavily import TavilyClient
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re
import requests
from core.config import settings



tavily = TavilyClient(
    api_key=settings.tavily_api_key
)

# @tool   
def web_search_tool(query: str):
    """Search the web for recent and reliable information on a topic. Returns Title, URLs and Content"""
    response = tavily.search(query=query, max_results=5)
    
    out = []
    
    for result in response["results"]:
        out.append(f"Title: {result["title"]}\n Url: {result["url"]}\n Content: {result["content"]}")
        
    return "\n....\n".join(out)


# @tool
def web_scrapper_tool(url: str):
    """
    Scrape and extract clean readable content from URL.
    uses multiple extraction strategies for better reliability
    """
    
    headers ={
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
            "AppleWebkit/537.36 (KHTML, like Gecko)"
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/"
    }
    
    try:
        #################
        # Fetch page 
        #################
        
        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )
        
        response.raise_for_status()
        
        html = response.text
        
        # option 1, good for articles and blogs
        extracted = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=False
        )
        
        if extracted and len(extracted.strip()) > 200:
            cleaned = re.sub(r"\s+", " ", extracted)
            return cleaned[: 5000]
        
        # option2, readability
        
        doc = Document(html)
        clean_html = doc.summary()
        soup = BeautifulSoup(clean_html, "html.parser") or BeautifulSoup(html, "html.parser") # fallback for full page extraction
        
        for tag in soup([
            "Script",
            "nav",
            "header",
            "aside",
            "footer",
            "style",
            "form"
        ]):
            tag.decompose()
        
        text = soup.get_text(separator=" ", strip=True)
        if text and len(text.strip()) > 200:
            cleaned = re.sub(r"\s+", " ", text)
            return cleaned[: 5000]
        return "Could not extract meaningful content from the page"
    
    except requests.exceptions.Timeout:
        return "Request time out while scrapping the page"
    except requests.exceptions.HTTPError as e:
        return f"HTTP error occured: {str(e)}"
    except Exception as e:
        return f"Could not scrape the URL: {str(e)}"



tools = [
    {
        "type": "function",
        "name": "web_search_tool",
        "description": "Search the web for recent and reliable information on a query. Returns Title, URLs and Content",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "object",
                    "description": "The query to perform the websearch on e.g 'Artificial Intelligence'"
                }
            },
            "required": ["query"],
            "additionalProperties": False
        }  
    },
   
    {
        "type": "function",
        "name": "web_scrapper_tool",
        "description": "Scrape and extract clean readable content from URL. uses multiple extraction strategies for better reliability",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "object",
                    "description": "the Url of the page to be scrapped"
                }
            },
            "required": ["url"],
            "additionalProperties": False
        }
    }
]