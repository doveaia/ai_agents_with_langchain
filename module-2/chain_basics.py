from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from rich.console import Console
from rich.markdown import Markdown

# 1. Le template : vos messages du module 1, mais avec des variables
prompt =  ChatPromptTemplate.from_messages([
    ("system","Tu es un expert en {domain}. Réponds en français."),
    ("human","{question}")
])
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

# 2. LA ligne du module : entrée → prompt → modèle → parseur
chain = prompt | llm | StrOutputParser()

# 3. On invoque avec un dict dont les clés = les variables du template
response = chain.invoke({"domain":"Python","question":"C'est quoi un décorateur ?"})
console = Console()
console.print(Markdown(response))