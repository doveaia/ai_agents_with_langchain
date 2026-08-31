from langchain_google_genai import ChatGoogleGenerativeAI
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

chat = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_tokens=1024,
    thinking_level="high",
    include_thoughts=True,
)

# Complex algorithmic problem
problem = """
Design an efficient algorithm to find the shortest path in a weighted graph using Dijkstra's algorithm.
The graph is represented as an adjacency list, and the function should return the shortest path from a given source node to a target node.
Additionally, provide an explanation of the time complexity of your solution.
"""

# Get response with thinking included
response = chat.invoke([
    ("system", "You are an experienced programmer and mathematical analyst"),
    ("human", problem),
])

console = Console()
for block in response.content:
    if block["type"] in ("thinking", "reasoning"):
        console.print(Panel(
            block.get("thinking") or block.get("reasoning") or "",
            title="🧠 Thinking",
            border_style="dim",
            style="dim italic",
        ))
    elif block["type"] == "text":
        console.print(Panel(
            Markdown(block["text"]),
            title="💬 Réponse",
            border_style="green",
        ))
