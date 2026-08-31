from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

console = Console()
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

system = SystemMessage(content="You are a helpful programming assistant.")

# Le LLM est SANS MÉMOIRE : il ne connaît que ce qu'on lui envoie dans invoke().
# C'est cette liste, renvoyée en entier à chaque tour, qui EST la mémoire du chat.
messages = [system]

console.print(Panel(
    "Commandes : [bold]/history[/bold] voir ce que le modèle reçoit · "
    "[bold]/reset[/bold] effacer la mémoire · [bold]quit[/bold] sortir",
    title="💬 Chat avec historique",
))

while True:
    user_input = input("User: ")

    if user_input.lower() in ["exit", "quit"]:
        print("Exiting the chat.")
        break

    if user_input == "/history":
        # Ce que le modèle recevra au prochain tour : TOUTE la conversation
        for i, msg in enumerate(messages):
            console.print(f"[dim]{i}. {type(msg).__name__}:[/dim] {msg.text[:80]}")
        continue

    if user_input == "/reset":
        messages = [system]
        console.print("[red]Mémoire effacée — le modèle a tout oublié.[/red]")
        continue

    messages.append(HumanMessage(content=user_input))

    # On n'envoie pas que la question : on renvoie TOUT l'historique
    console.print(f"[dim]📤 envoi de {len(messages)} messages au modèle[/dim]")
    response = llm.invoke(messages)

    # La réponse rejoint l'historique : le modèle « se souviendra » d'elle au tour suivant
    messages.append(response)

    console.print(Markdown(response.text))
