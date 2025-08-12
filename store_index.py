from dotenv import load_dotenv
import os 
from pinecone import Pinecone
from src.helper import load_pdf_files, text_split, download_embeddings, json_load, json_data_to_document
from pinecone import ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from langchain_core.documents import Document
from langchain_chroma import Chroma


load_dotenv()
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

os.environ["PINECONE_API_KEY"] = PINECONE_API_KEY
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY


def dosya():
    extracted_data = load_pdf_files(data="C:\\Users\\muham\\Desktop\\Klasorler\\YapayZeka\\LangchainProjeler\\MedicalChatbot\\medical_chatbot\\test")
    text_chunks = text_split(extracted_data)


    json_data = json_load("C:\\Users\\muham\\Desktop\\Klasorler\\YapayZeka\\LangchainProjeler\\MedicalChatbot\\medical_chatbot\\data\\data.json")
    json_document = json_data_to_document(json_data)
    json_document_splitt = text_split(json_document)

embeddings = download_embeddings()

# ______________________________________________ Pinecone VectörDB ______________________________________________
pinecone_api_key = PINECONE_API_KEY
pc = Pinecone(api_key=pinecone_api_key)

index_name = "imam-test"
if not pc.has_index(index_name):
    pc.create_index(
        name= index_name,
        dimension=3072,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )

    docSearch = PineconeVectorStore.from_documents(
        documents=json_document_splitt,
        embedding=embeddings,
        index_name=index_name
    )
index = pc.Index(index_name)

# def create_chroma_db():
#     docSearch = Chroma.from_documents(
#         documents=json_document_splitt,
#         embedding=embeddings,
#         persist_directory=index_name
#     )
#     return docSearch

def add_document_to_index(index_name, embedding, content, metadata):
    eklenecek_dokuman = Document(
        page_content=content,
        metadata=metadata
    )

    docSearch = PineconeVectorStore(
        index_name = index_name,
        embedding=embedding,
    )
    docSearch.add_documents(documents=[eklenecek_dokuman])
    return docSearch

# docSearch = add_document_to_index(
#     index_name,
#     embeddings, 
#     "muhammed said'in babasının adı Eymen Elsalihtir", 
#     {"soyad": "elsalih"}
# )