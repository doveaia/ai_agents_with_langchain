from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from rich.console import Console
from rich.markdown import Markdown

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

prompt =  ChatPromptTemplate.from_messages([
    ("system","Tu es un expert en {domain}. Réponds en français."),
    ("human","{question}")
])

chain = prompt | llm | StrOutputParser()

console = Console() 
# 1- lecl => invoke et la version asynchrone ainvoke
console.rule("[bold cyan]1 - invoke : réponse complète")
response = chain.invoke({"domain": "IA", "question": "Dit bonjour"})
console.print(Markdown(response))

# 2- lecl => stream et la version asynchrone astream
console.rule("[bold cyan]2 - stream : réponse morceau par morceau")
for chunk in chain.stream({"domain": "IA", "question": "Dit bonjour"}):
    print(chunk, end="",flush=True)
console.print()

# 3- lecl => batch : plusieurs entrées en parallèle, une liste de réponses
console.rule("[bold cyan]3 - batch : plusieurs questions d'un coup")
responses = chain.batch([
    {"domain": "langues", "question": "Dit bonjour en anglais"},
    {"domain": "langues", "question": "Dit bonjour"},
])
console.rule("[dim]réponse 1", align="left")
console.print(Markdown(responses[0]))
console.rule("[dim]réponse 2", align="left")
console.print(Markdown(responses[1]))
