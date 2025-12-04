import os
import logging
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_pinecone import PineconeVectorStore
from langchain_community.embeddings import HuggingFaceEmbeddings
from .prompt_templates import rag_prompt
from langchain_community.tools.tavily_search import TavilySearchResults

logger = logging.getLogger(__name__)

# Get env variables
try:
    index_name = os.environ["index_name"]
    model = os.environ["model"]
except KeyError as e:
    logger.error(f"Missing required environment variable: {e}")
    raise RuntimeError(f"Missing required environment variable: {e}. Please check your .env file.")

# Initialize embeddings
try:
    logger.info("Initializing embedding model...")
    embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')
    logger.info("Embedding model initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize embedding model: {e}")
    raise RuntimeError(f"Failed to initialize embedding model: {e}")

# Initialize Pinecone vector store
try:
    logger.info(f"Connecting to Pinecone index: {index_name}")
    docsearch = PineconeVectorStore.from_existing_index(index_name=index_name, embedding=embeddings)
    retriever = docsearch.as_retriever(search_type="similarity", search_kwargs={"k": 5})
    logger.info("Successfully connected to Pinecone")
except Exception as e:
    logger.error(f"Failed to connect to Pinecone: {e}")
    raise RuntimeError(f"Failed to connect to Pinecone index '{index_name}': {e}. Please check your PINECONE_API_KEY and index name.")

# Initialize Tavily search
try:
    tavily_search = TavilySearchResults(max_results=3)
    logger.info("Tavily search initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Tavily search: {e}")
    raise RuntimeError(f"Failed to initialize Tavily search: {e}. Please check your TAVILY_API_KEY.")

# Initialize LLM
try:
    logger.info(f"Initializing LLM: {model}")
    llm = ChatGoogleGenerativeAI(model=model, temperature=0.3, max_tokens=1024)
    logger.info("LLM initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize LLM: {e}")
    raise RuntimeError(f"Failed to initialize LLM '{model}': {e}. Please check your GOOGLE_API_KEY.")

rag_chain = rag_prompt | llm

__all__ = ["llm", "retriever", "rag_chain", "tavily_search"]
