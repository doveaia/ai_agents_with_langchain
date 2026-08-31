from langchain_google_genai import ChatGoogleGenerativeAI   
from langchain_core.messages import SystemMessage, HumanMessage  
from rich.console import Console
from rich.markdown import Markdown

chat = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

messages = [
    SystemMessage(content="You are a helpful programming assistant."),
    HumanMessage(content="Write a Python function that calculates the factorial of a number."),
]
response  = chat.invoke(messages)
console = Console()
console.print(Markdown(response.text))
