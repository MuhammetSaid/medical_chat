from langchain.document_loaders import DirectoryLoader, PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore
from langchain_core.documents import Document
import os
import json 


def load_pdf_files(data):
    loader = DirectoryLoader(
        data,
        glob="*.pdf",
        loader_cls=PyPDFLoader
    )
    documents = loader.load()
    return documents

def text_split(minimal_text):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap = 20
    )
    text_hcunk = splitter.split_documents(minimal_text)
    return text_hcunk


def download_embeddings():
    """
        Download and return the huggingface embeddings model
    """
    model_name = "text-embedding-3-large"
    embeddings= OpenAIEmbeddings(
        model= model_name,
        api_key=os.getenv("OPENAI_API_KEY")
    )
    return embeddings

def connect_vectore_store(index_name, embedding):
    docSearch = PineconeVectorStore.from_existing_index(
        index_name=index_name,
        embedding=embedding
    )
    return docSearch


def json_load(dir):
    with open (dir, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["tafsirs"]


def json_data_to_document(tafsirs):
    documents = []
    for tafsir in tafsirs:
        content = tafsir["tafsir_text"]
        id = tafsir["id"]
        ayahs = tafsir["tafsir_ayahs_meal"]
        surah_number = tafsir["surah_number"]
        surah_name = tafsir["surah_name"]
        surah_english_name = tafsir["surah_english_name"]
        surah_english_name_translation = tafsir["surah_english_name_translation"]
        surah_revelation_type = tafsir["surah_revelation_type"]
        ayahs_numbers = ""
        for ayah in tafsir["tafsir_ayahs"]:
            ayahs_numbers += str(ayah["numberInSurah"])
            ayahs_numbers+= ", "
        mdata = {}
        mdata["id"] = id
        mdata["ayahs"] = ayahs
        mdata["surah_number"] = surah_number
        mdata["surah_name"] = surah_name
        mdata["surah_english_name"] = surah_english_name
        mdata["surah_english_name_translation"] = surah_english_name_translation
        mdata["surah_revelation_type"] = surah_revelation_type
        mdata["ayahs_numbers"] = ayahs_numbers
        document = Document(
            page_content=content,
            metadata = mdata
        )
        documents.append(document)

    return documents

