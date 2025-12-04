import os
import sys
from dotenv import load_dotenv

load_dotenv()

# Validate required environment variables
REQUIRED_VARS = [
    "PINECONE_API_KEY",
    "GOOGLE_API_KEY", 
    "GROQ_API_KEY",
    "TAVILY_API_KEY",
    "index_name",
    "model"
]

missing_vars = [var for var in REQUIRED_VARS if not os.getenv(var)]

if missing_vars:
    print(f"ERROR: Missing required environment variables: {', '.join(missing_vars)}")
    print("\nPlease create a .env file in the root directory with the following variables:")
    print("  PINECONE_API_KEY=your_pinecone_api_key")
    print("  GOOGLE_API_KEY=your_gemini_api_key")
    print("  GROQ_API_KEY=your_groq_api_key")
    print("  TAVILY_API_KEY=your_tavily_api_key")
    print("  index_name=your_pinecone_index_name")
    print("  model=gemini-2.0-flash")
    sys.exit(1)

os.environ["PINECONE_API_KEY"] = os.getenv("PINECONE_API_KEY")
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_API_KEY")
os.environ["index_name"] = os.getenv("index_name")
os.environ["model"] = os.getenv("model")

