from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from prompt.prompt import system_prompt
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from src.helper import connect_vectore_store
from store_index import embeddings
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from langchain.tools import Tool
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Gerekirse burayı değiştir
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class FormData(BaseModel):
    question: str

prompt = ChatPromptTemplate.from_messages([
    ("system", "Sen bir islamic asistan botsun."),
    ("human", "Soru: {input}\nBağlam: {context}")
])

llm = ChatOpenAI(model="gpt-3.5-turbo")

docsearch = connect_vectore_store("medical-chatbot", embeddings)
retriever = docsearch.as_retriever(search_type = "similarity", search_kwargs={"k": 9})
question_answer_chain = create_stuff_documents_chain(llm, prompt)



rag_chain = create_retrieval_chain(retriever, question_answer_chain)

def rag_search(query):
    """Performs RAG-based information retrieval from documents on a specific topic."""

    print ("------------------------- __RAG Aracı Çalışıyor__ -------------------------")
    result = rag_chain.invoke({"input": query})
    print ("______________________________________________________")
    print (result)
    print ("______________________________________________________")
    return result

rag_tool = Tool(
    name="RAGSearch",   
    func=rag_search,
    description="islami konular hakkında belgelerden RAG tabanlı bilgi araması yapar."
)

tools = [rag_tool]
checkpointer = MemorySaver()
agent_executor = create_react_agent(
    llm,
    tools,
    prompt=system_prompt
)

@app.post("/ask")
def Ask(data:FormData):
    question = data.question
    response = rag_chain.invoke({"input": question})
    return response

@app.post("/rag_search")
def rag_search(data:FormData):
    question = data.question
    response = agent_executor.invoke(
        {"messages": [HumanMessage(content=question)]}
    )
    return response
