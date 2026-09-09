# chat_lcel.py
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

prompt = ChatPromptTemplate.from_messages([
    ("system", "Tu es un assistant de programmation. Réponds en français."),
    MessagesPlaceholder("history"),   # ← toute la conversation passée
    ("human", "{question}"),
])

chain = prompt | llm | StrOutputParser()

history = []   # la mémoire, toujours gérée par vous

while True:
    question = input("User: ")
    if question.lower() in ("quit", "exit"):
        break

    answer = chain.invoke({"history": history, "question": question})
    print(answer)

    # On archive le tour : c'est lui que le placeholder réinjectera au tour suivant
    history.extend([HumanMessage(content=question), AIMessage(content=answer)])
