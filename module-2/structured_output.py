from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from rich.console import Console
from rich.markdown import Markdown

# 1. Le schéma de sortie : les descriptions guident le modèle
class AnalyzeEmail(BaseModel):
    name: str = Field(description="Nom de l'expéditeur")
    email: str = Field(description="Adresse e-mail de l'expéditeur")
    subject: str = Field(description="Sujet de l'e-mail")  
    urgency: bool = Field(description="La demande est-elle urgente ?")

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

# 2. La magie : contraindre à répondre selon le schéma
structured_llm  = llm.with_structured_output(AnalyzeEmail)

prompt = ChatPromptTemplate.from_messages([
    ("system","Tu analyses les emails rentrants"),
    ("human","{email_text}")
])

chain = prompt | structured_llm

email = """
Bonjour, je suis Marie Dupont (marie.dupont@acme.fr).
Notre serveur de prod est down depuis 2h, merci de nous rappeler AU PLUS VITE.
"""

response = chain.invoke({"email_text": email })
console = Console()
console.print(type(response))
console.print(response.name , "|", response.email, "|", response.subject, "|", response.urgency)
