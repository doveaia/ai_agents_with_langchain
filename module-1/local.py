from langchain_huggingface import ChatHuggingFace,HuggingFacePipeline
from langchain_core.messages import SystemMessage, HumanMessage
from rich.console import Console
from rich.markdown import Markdown

llm  = HuggingFacePipeline.from_model_id(
    model_id="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    task="text-generation",
    pipeline_kwargs=dict(
        max_new_tokens=512, 
        do_sample=True,
        repetition_penalty=1.03,
        ),
)
chat_model = ChatHuggingFace(llm=llm)

messages = [
    SystemMessage(content="You are a helpful assistant."),
    HumanMessage(content="Explain the difference between supervised and unsupervised learning in machine learning."),
]
response  = chat_model.invoke(messages)
console = Console()
console.print(Markdown(response.text))