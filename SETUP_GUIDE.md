# 🚀 HealthGuru AI - Complete Setup Guide

## 📋 Prerequisites

Before you begin, ensure you have the following:

- **Python 3.9+** (tested with Python 3.12)
- **pip** (Python package manager)
- **Git** (for cloning the repository)
- **API Keys** for:
  - Google Gemini (for LLM)
  - Pinecone (for vector database)
  - Groq (for image processing)
  - Tavily (for web search)

---

## 🛠️ Step 1: Clone the Repository

```bash
git clone https://github.com/Nithin-ganiga/healthGuru-AI.git
cd healthGuru-AI
```

---

## 🔑 Step 2: Obtain API Keys

### **Google Gemini API Key**
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key (starts with `AI...`)

### **Pinecone API Key**
1. Visit [Pinecone Console](https://app.pinecone.io/)
2. Sign up/Sign in
3. Go to "API Keys" section
4. Copy your API key
5. **Create an index:**
   - Click "Create Index"
   - Name: `healthguru` (or your choice)
   - Dimensions: `384`
   - Metric: `cosine`
   - Cloud: `AWS` or `GCP`
   - Region: Choose closest to you

### **Groq API Key**
1. Visit [Groq Console](https://console.groq.com/)
2. Sign up/Sign in
3. Navigate to API Keys
4. Create a new API key
5. Copy the key

### **Tavily API Key**
1. Visit [Tavily](https://tavily.com/)
2. Sign up for an account
3. Go to API section
4. Copy your API key

---

## ⚙️ Step 3: Configure Environment Variables

### Create `.env` file

```bash
# Copy the example file
cp .env.example .env

# Edit the .env file with your favorite editor
nano .env   # or vim .env, or code .env
```

### Fill in your API keys

```env
GOOGLE_API_KEY=AIza...your_actual_key...
PINECONE_API_KEY=pcsk_...your_actual_key...
GROQ_API_KEY=gsk_...your_actual_key...
TAVILY_API_KEY=tvly-...your_actual_key...
index_name=healthguru
model=gemini-2.0-flash
SECRET_KEY=your_secret_key_here
```

**Generate a secure SECRET_KEY:**
```bash
python -c "import os; print(os.urandom(24).hex())"
```

---

## 📦 Step 4: Install Dependencies

### Option A: Using pip (Recommended)

```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Option B: Using conda

```bash
conda create -n healthguru python=3.12
conda activate healthguru
pip install -r requirements.txt
```

### Common Installation Issues

**Issue: PyAudio fails to install**
```bash
# On Ubuntu/Debian:
sudo apt-get install portaudio19-dev python3-pyaudio

# On macOS:
brew install portaudio

# On Windows:
# Download wheel from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
pip install PyAudio‑0.2.11‑cp312‑cp312‑win_amd64.whl
```

**Note:** PyAudio is optional (only needed for voice input feature)

---

## 📊 Step 5: Load Data into Pinecone

Before running the application, you need to populate the Pinecone vector database with medical documents.

### Prepare your data

1. Place your medical PDF documents in the `Data/` folder
2. Supported sources (examples):
   - Mayo Clinic PDFs
   - NIH/PubMed articles
   - MedlinePlus documents
   - Medical textbooks

### Run the data loading script

```bash
python Pinecone_load.py
```

**What this does:**
- Loads PDFs from `Data/` directory
- Splits text into 500-character chunks
- Generates embeddings using `sentence-transformers/all-MiniLM-L6-v2`
- Uploads vectors to your Pinecone index

**Expected output:**
```
Loading PDFs from Data/...
Loaded 1,234 documents
Splitting text into chunks...
Created 5,678 chunks
Generating embeddings...
Uploading to Pinecone index: healthguru
✓ Upload complete!
```

**⏱️ Time estimate:** 5-30 minutes depending on data size

---

## 🚀 Step 6: Run the Application

```bash
python app.py
```

**Expected output:**
```
 * Serving Flask app 'app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

---

## 🌐 Step 7: Access the Application

1. Open your web browser
2. Navigate to: `http://localhost:5000` or `http://127.0.0.1:5000`
3. You should see the HealthGuru AI interface

### Test the application

**Text Query:**
- Type: "What are the symptoms of diabetes?"
- Click Send
- You should receive a detailed response

**Image Query:**
- Upload a medical image (symptom photo, medicine packaging)
- Optionally add text: "What is this?"
- Click Send
- The system will analyze the image and respond

---

## 🧪 Step 8: Verify Setup

### Run system health checks

Create a simple test script `test_setup.py`:

```python
import os
from dotenv import load_dotenv

load_dotenv()

# Check environment variables
required_vars = ["PINECONE_API_KEY", "GOOGLE_API_KEY", "GROQ_API_KEY", "TAVILY_API_KEY"]
missing = [var for var in required_vars if not os.getenv(var)]

if missing:
    print(f"❌ Missing variables: {missing}")
else:
    print("✅ All environment variables set")

# Test imports
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    print("✅ LangChain imports working")
except Exception as e:
    print(f"❌ Import error: {e}")

# Test Pinecone connection
try:
    from langchain_pinecone import PineconeVectorStore
    from langchain_community.embeddings import HuggingFaceEmbeddings
    embeddings = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')
    print("✅ Embeddings model loaded")
except Exception as e:
    print(f"❌ Embeddings error: {e}")

print("\n🎉 Setup verification complete!")
```

Run it:
```bash
python test_setup.py
```

---

## 🐛 Troubleshooting

### Issue: "Missing required environment variables"

**Solution:**
- Ensure `.env` file exists in the root directory
- Check that all API keys are present
- Verify no extra spaces or quotes around values

### Issue: "Failed to connect to Pinecone"

**Solution:**
- Verify your `PINECONE_API_KEY` is correct
- Check your `index_name` matches the Pinecone dashboard
- Ensure the index exists and has dimension=384

### Issue: "ImportError: No module named ..."

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: "Port 5000 already in use"

**Solution:**
```bash
# Option 1: Kill process using port 5000
# On Linux/Mac:
lsof -ti:5000 | xargs kill -9

# Option 2: Use a different port
# Edit app.py, change last line to:
app.run(debug=True, port=5001)
```

### Issue: Slow response times

**Possible causes:**
- First query loads embedding model (30s-1min)
- Subsequent queries should be faster (2-5s)
- Check your internet connection (API calls)
- Verify Pinecone region is close to you

---

## 🔧 Advanced Configuration

### Production Deployment

**Use Gunicorn for production:**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**Environment variables for production:**
```env
FLASK_ENV=production
SECRET_KEY=<use strong random key>
```

### Enable Rate Limiting

```bash
pip install flask-limiter
---

## 🎓 Learning Resources

- **LangChain Docs:** https://python.langchain.com/
- **LangGraph Tutorial:** https://langchain-ai.github.io/langgraph/
- **Pinecone Docs:** https://docs.pinecone.io/
- **RAG Best Practices:** https://www.pinecone.io/learn/retrieval-augmented-generation/

