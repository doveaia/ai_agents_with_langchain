from langchain_google_genai import GoogleGenerativeAI

# Initialize the Google Generative AI model
llm = GoogleGenerativeAI(model="gemini-3.5-flash-lite")

response  = llm.invoke("Tell me a joke about programming.")

print(response)