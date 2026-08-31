from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from rich.console import Console
from rich.markdown import Markdown
import base64

with open("robot.png", "rb") as f:
    img_bytes = f.read()
    base64_img = base64.b64encode(img_bytes).decode("utf-8")

prompt = [{"type": "text", "text": "What is in this image?"},
          {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_img}"}}
          ]

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite",temperature=0)

response = llm.invoke([HumanMessage(content=prompt)])
console = Console()
console.print(Markdown(response.text))