import json

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from tools.tools import web_scrapper_tool, web_search_tool, tools
from core.config import settings
from prompts import writer_prompt, critic_prompt
from openai import OpenAI


llm = ChatOpenAI(
    api_key=settings.OPENAI_API_KEY,
    model="gpt-4.1",
    temperature=0
)

# 1st agent 
def build_search_agent():
   return create_agent(
       model=llm,
       tools=[web_search_tool]     
   )
   
# 2nd agent  
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[web_scrapper_tool]
    )
    

# writer chain
writer_chain = writer_prompt | llm | StrOutputParser()

# critic chain
critic_chain = critic_prompt | llm | StrOutputParser()


# --------------------------
# custom
# --------------------------



client = OpenAI(
    api_key=settings.OPENAI_API_KEY
)

def search_agent(input: str):
    response = client.responses.create(
        model="gpt-4.1",
        tools=[tools[0]],
        instructions="You are an agent that searches the web for recent and reliable information on a query",
        input=input
    )
    
    input_list = [] + response.output  
    for item in response.output:   
        if item.type == "function_call":
            if item.name == "web_search_tool":
                arg = json.loads(item.arguments)["query"]
                output = web_search_tool(arg)
                input_list.append(
                    {
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": json.dumps(output)
                    }
                )
    response = client.responses.create(
        model="gpt-4.1",
        tools=[tools[0]],
        instructions="You are an agent that searches the web for recent and reliable information on a query",
        input=input_list
    )
    return response.output_text

   
def scrapper_agent(input: str):
    response = client.responses.create(
        model="gpt-4.1",
        tools=tools,
        instructions="You are an agent that scrape and extract clean readable content from URL",
        input=input,
        tool_choice={"type": "function", "name": "web_scrapper_tool"}
    )
    
    input_list = [] + response.output
    
    for item in response.output:
        if item.type == "function_call":
            if item.name == "web_scrapper_tool":
                arg = json.loads(item.arguments)["url"]
                result = web_scrapper_tool(arg)
                input_list.append(
                    {
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": result
                    }
                )
    
    response = client.responses.create(
        model="gpt-4.1",
        tools=tools,
        instructions="You are an agent that scrape and extract clean readable content from URL",
        input=input_list,
    )
    return response.output_text 


def writer_agent(topic, research):
    system, human = writer_prompt.format_messages(topic=topic, research=research)
    response = client.responses.create(
        model="gpt-4.1",
        instructions=system.content,
        input=human.content,
    )
    return response.output_text


def critic_agent(report):
    system, human = critic_prompt.format_messages(report=report)
    response = client.responses.create(
        model="gpt-4.1",
        instructions=system.content,
        input=human.content,
    )
    return response.output_text
