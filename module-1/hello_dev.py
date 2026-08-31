from langchain_community.llms import FakeListLLM


# Initialize the FakeListLLM model
llm = FakeListLLM(responses=["Hello, world!"])

response = llm.invoke("What is the capital of France?")

print(response)