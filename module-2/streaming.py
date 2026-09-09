from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

prompt =  ChatPromptTemplate.from_messages([
    ("system","Tu es un expert en {domain}. Réponds en français."),
    ("human","{question}")
])

chain = prompt | llm | StrOutputParser()

# end="" — remplace le caractère ajouté après l'affichage. Par défaut print() termine par \n, ce qui mettrait chaque morceau sur sa
#  propre ligne
#  flush=True — force l'écriture immédiate à l'écran.
for chunk in chain.stream({"domain": "IA", "question": "Explique le RAG"}):
    print(chunk, end="", flush=True)
