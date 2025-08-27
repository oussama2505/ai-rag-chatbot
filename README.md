# 🤖 Intelligent Knowledge-Base Chatbot

A powerful RAG (Retrieval-Augmented Generation) chatbot that answers questions based on your custom dataset using LangChain, OpenAI, and FAISS.

![Chatbot Demo](demo.gif)

## ✨ Features

- **Document Ingestion**: Upload and process text, markdown, and PDF documents
- **Intelligent Q&A**: Context-aware responses using RAG technology
- **Chat Memory**: Maintains conversation context throughout the session
- **Modern UI**: Beautiful Streamlit interface with responsive design
- **FastAPI Backend**: RESTful API for easy integration
- **Vector Search**: FAISS-powered semantic search for accurate retrieval
- **Easy Deployment**: Docker support for production deployment

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Backend**: FastAPI
- **AI/ML**:
  - LangChain (RAG framework)
  - OpenAI GPT-3.5-turbo (LLM)
  - OpenAI Embeddings (text-embedding-ada-002)
  - FAISS (vector database)
- **Languages**: Python 3.8+

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone the repository** (if applicable) or navigate to the project directory:
   ```bash
   cd ai-rag-chatbot
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your OpenAI API key:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

### Usage

#### Option 1: Web Interface (Recommended)

1. **Start the FastAPI backend**:
   ```bash
   python api.py
   ```

2. **Start the Streamlit frontend** (in a new terminal):
   ```bash
   streamlit run streamlit_app.py
   ```

3. **Open your browser** and navigate to `http://localhost:8501`

#### Option 2: Console Interface

Run the chatbot directly in the terminal:
```bash
python app.py
```

## 📁 Project Structure

```
ai-rag-chatbot/
├── api.py                 # FastAPI backend server
├── app.py                 # Core chatbot logic and console interface
├── streamlit_app.py       # Streamlit web interface
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── data/                  # Knowledge base documents
│   ├── ai_overview.txt
│   ├── machine_learning.txt
│   └── rag_system.txt
├── vectorstore/           # FAISS vector database (auto-generated)
└── README.md
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | Required |
| `APP_TITLE` | Application title | "Intelligent Knowledge-Base Chatbot" |
| `APP_DESCRIPTION` | Application description | RAG-powered chatbot description |
| `VECTOR_DB_PATH` | Path to vector database | "./vectorstore" |
| `DATA_PATH` | Path to knowledge base documents | "./data" |
| `OPENAI_MODEL` | OpenAI model to use | "gpt-3.5-turbo" |
| `EMBEDDING_MODEL` | Embedding model | "text-embedding-ada-002" |
| `TEMPERATURE` | Response randomness (0-1) | 0.1 |

### Customization

#### Adding Documents

1. **Via Web Interface**: Use the file uploader in the sidebar
2. **Manual**: Place documents in the `data/` folder and rebuild the vectorstore:
   ```bash
   curl -X POST http://localhost:8000/rebuild-vectorstore
   ```

#### Supported Formats
- Text files (`.txt`)
- Markdown files (`.md`)
- PDF documents (`.pdf`)

## 🤖 How It Works

1. **Document Processing**:
   - Documents are split into manageable chunks
   - Text embeddings are generated using OpenAI
   - Embeddings are stored in FAISS vector database

2. **Question Answering**:
   - User query is converted to embedding
   - FAISS retrieves most relevant document chunks
   - Retrieved context is passed to LLM for answer generation
   - Response maintains conversation history

3. **RAG Benefits**:
   - Answers grounded in your documents
   - Reduces hallucinations
   - Supports domain-specific knowledge
   - Easy to update knowledge base

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/health` | GET | Health check |
| `/chat` | POST | Send chat message |
| `/upload` | POST | Upload document |
| `/rebuild-vectorstore` | POST | Rebuild vector database |
| `/documents` | GET | List documents |

### Example API Usage

```bash
# Chat with the bot
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is machine learning?", "chat_history": []}'

# Upload a document
curl -X POST http://localhost:8000/upload \
  -F "file=@document.txt"
```

## 🐳 Docker Deployment

### Prerequisites

- Docker and Docker Compose installed
- OpenAI API key

### Quick Start with Docker Compose (Recommended)

1. **Clone the repository and navigate to the project:**
   ```bash
   cd ai-rag-chatbot
   ```

2. **Create environment file:**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

3. **Run the application:**
   ```bash
   docker-compose up --build
   ```

4. **Access the application:**
   - **Frontend (Streamlit)**: http://localhost:8501
   - **Backend API**: http://localhost:8000

### Docker Commands

#### Build and Run Individual Services

```bash
# Build the Docker image
docker build -t rag-chatbot .

# Run FastAPI backend only
docker run -p 8000:8000 -e OPENAI_API_KEY=your_key_here rag-chatbot

# Run Streamlit frontend only
docker run -p 8501:8501 -e OPENAI_API_KEY=your_key_here rag-chatbot streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

#### Docker Compose Management

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up --build --force-recreate

# Clean up
docker-compose down --volumes --remove-orphans
```

### Environment Variables for Docker

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | Required |
| `APP_TITLE` | Application title | "Intelligent Knowledge-Base Chatbot" |
| `APP_DESCRIPTION` | Application description | RAG-powered chatbot description |
| `VECTOR_DB_PATH` | Path to vector database | "./vectorstore" |
| `DATA_PATH` | Path to knowledge base documents | "./data" |
| `OPENAI_MODEL` | OpenAI model to use | "gpt-3.5-turbo" |
| `EMBEDDING_MODEL` | Embedding model | "text-embedding-ada-002" |
| `TEMPERATURE` | Response randomness (0-1) | 0.1 |

### Production Deployment

For production deployment, consider:

1. **Use environment-specific compose files:**
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up
   ```

2. **Set resource limits:**
   ```yaml
   services:
     backend:
       deploy:
         resources:
           limits:
             memory: 1G
             cpus: '1.0'
   ```

3. **Use Docker secrets for API keys:**
   ```bash
   echo "your_openai_api_key" | docker secret create openai_api_key
   ```

4. **Set up reverse proxy (nginx):**
   ```bash
   docker run -d -p 80:80 --name nginx-proxy nginx
   ```

### Troubleshooting Docker Issues

#### Common Problems

1. **Port already in use:**
   ```bash
   # Find process using port
   lsof -i :8000
   # Kill process
   kill -9 <PID>
   ```

2. **Permission issues:**
   ```bash
   # Fix data directory permissions
   sudo chown -R 1000:1000 data/
   sudo chown -R 1000:1000 vectorstore/
   ```

3. **Build fails:**
   ```bash
   # Clean Docker cache
   docker system prune -a
   # Rebuild without cache
   docker-compose build --no-cache
   ```

4. **Out of disk space:**
   ```bash
   # Clean unused Docker resources
   docker system prune -a --volumes
   ```

## 🔍 Troubleshooting

### Common Issues

1. **"OpenAI API key not configured"**
   - Ensure `.env` file exists with valid `OPENAI_API_KEY`

2. **"API Status: Disconnected"**
   - Start the FastAPI server: `python api.py`
   - Check if port 8000 is available

3. **Slow responses**
   - Reduce chunk size in vectorstore configuration
   - Use fewer retrieval results (k parameter)

4. **Out of memory errors**
   - Process documents in smaller batches
   - Use CPU version of FAISS for large datasets

### Performance Optimization

- **Chunk Size**: Experiment with 500-2000 tokens
- **Overlap**: Use 10-20% overlap between chunks
- **Retrieval Count**: Start with k=3, increase if needed
- **Model Selection**: Consider GPT-4 for complex domains

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [LangChain](https://langchain.com/) for the RAG framework
- [OpenAI](https://openai.com/) for the LLM and embeddings
- [FAISS](https://github.com/facebookresearch/faiss) for vector search
- [Streamlit](https://streamlit.io/) for the web interface
- [FastAPI](https://fastapi.tiangolo.com/) for the backend API

## 📞 Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Contact: [Your contact information]

---

**Built with ❤️ using LangChain, OpenAI, and FAISS**
