from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature= 0
)

response = llm.invoke(
    "Explain AI Infra Role In 2-3 lines"
)
print(response.content)