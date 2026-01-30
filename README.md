# RAG Binary Quantization

Production-ready RAG (Retrieval-Augmented Generation) system comparing **standard vector search** with **binary quantization** for faster retrieval.

Converted from Jupyter notebook experiment to a clean, modular, testable Python project using Poetry.

## 🎯 Features

- ✅ **Two Retriever Modes**: Standard vector search vs Binary quantized (10-15x faster)
- ✅ **Modular Architecture**: Easy to swap components (embeddings, vector stores, LLMs)
- ✅ **Type-Safe Configuration**: Pydantic settings with environment variable support
- ✅ **Production Ready**: Logging, metrics tracking, error handling
- ✅ **CLI Tools**: Setup, build, query, benchmark, interactive mode
- ✅ **Tested**: Unit and integration tests with pytest
- ✅ **Qdrant Vector Store**: With optional binary quantization
- ✅ **Ollama LLM**: Local LLM integration

## 📊 Performance Comparison

| Retriever Type        | Avg Query Time | Speedup |
|-----------------------|----------------|---------|
| Standard              | ~0.5-0.7s      | 1.0x    |
| Binary Quantized      | ~0.04s         | 10-15x  |

Binary quantization trades minimal accuracy for significant speed improvements.

## 🚀 Quick Start Options

### Option 1: Docker (Recommended)

**Easiest setup** - All services in containers:

```bash
# Start services
make docker-up

# Pull Ollama model
make ollama-pull

# Verify services
make services-status

# Use locally or in Docker
poetry install
poetry run build-all
poetry run query-bq "Who invented the telephone?"
```

📖 **Full Docker guide:** See [DOCKER.md](DOCKER.md)

### Option 2: Local Installation

**Full control** - Install everything locally:

```bash
# Setup services (Qdrant + Ollama)
docker run -d -p 6333:6333 qdrant/qdrant
ollama pull llama3.2:1b

# Install and run
poetry install
poetry run build-all
poetry run rag-interactive
```

📖 **Step-by-step guide:** See [QUICKSTART.md](QUICKSTART.md)

## 🏗️ Architecture

```
┌─────────────┐
│   SQuAD     │
│  Dataset    │
└──────┬──────┘
       │
       v
┌──────────────────┐
│  HuggingFace     │
│  Embedder        │
│ (nomic-ai/...)   │
└──────┬───────────┘
       │
       v
┌──────────────────┐      ┌──────────────────┐
│  Qdrant Vector   │      │  Qdrant Vector   │
│  Store (Standard)│      │  Store (BQ)      │
└──────┬───────────┘      └──────┬───────────┘
       │                         │
       v                         v
┌──────────────────┐      ┌──────────────────┐
│  Standard        │      │  Binary Quantized│
│  Retriever       │      │  Retriever       │
└──────┬───────────┘      └──────┬───────────┘
       │                         │
       └────────┬────────────────┘
                v
         ┌──────────────┐
         │ RAG Pipeline │
         └──────┬───────┘
                │
                v
         ┌──────────────┐
         │ Ollama LLM   │
         │ (llama3.2)   │
         └──────────────┘
```

## 📦 Installation

### Prerequisites

- Python 3.10 or 3.11
- Poetry
- Qdrant server running (localhost:6333)
- Ollama running (localhost:11434) with llama3.2:1b model

### Setup Qdrant

```bash
# Using Docker
docker run -p 6333:6333 qdrant/qdrant

# Or install locally (see https://qdrant.tech/documentation/quick-start/)
```

### Setup Ollama

```bash
# Install Ollama (see https://ollama.ai)
ollama pull llama3.2:1b
```

### Install Project

```bash
# Clone repository
cd rag-binary-quantization

# Install dependencies
poetry install

# Copy environment template
cp .env.example .env

# Edit .env if needed (defaults should work)
```

## 🚀 Quick Start

### 1. Setup Data

Download and prepare the SQuAD dataset:

```bash
poetry run setup-data
```

### 2. Build Indexes

Build both vector store indexes:

```bash
# Build both (recommended for first time)
poetry run build-all

# Or build individually
poetry run build-standard   # Standard index only
poetry run build-bq         # Binary quantized index only
```

This will:
- Load ~18,900 unique contexts from SQuAD
- Generate embeddings (takes ~30 minutes)
- Create Qdrant collections
- Ingest vectors

### 3. Query the System

```bash
# Query with standard retriever
poetry run query-standard "Who invented the telephone?"

# Query with binary quantized retriever (faster)
poetry run query-bq "Who invented the telephone?"

# Compare both side-by-side
poetry run query-compare "Who invented the telephone?"
```

### 4. Interactive Mode

```bash
poetry run rag-interactive
```

This launches an interactive CLI where you can:
- Choose retriever type
- Ask multiple questions
- View retrieved contexts
- Compare results

### 5. Benchmark

Compare performance across multiple queries:

```bash
poetry run benchmark
```

## 📁 Project Structure

```
rag-binary-quantization/
├── pyproject.toml              # Poetry configuration
├── README.md                   # This file
├── .env.example                # Environment variables template
│
├── src/rag_bq/                 # Main package
│   ├── config/                 # Configuration (Pydantic)
│   ├── data/                   # Data loading (SQuAD)
│   ├── embeddings/             # Embedding models
│   ├── vector_stores/          # Vector store implementations
│   ├── retrievers/             # Retriever implementations
│   ├── rag/                    # RAG pipeline
│   ├── llm/                    # LLM wrapper (Ollama)
│   └── utils/                  # Utilities (logging, batching, metrics)
│
├── scripts/                    # Executable scripts
│   ├── setup_data.py          # Data setup
│   ├── build_indexes.py       # Index building
│   ├── run_comparison.py      # Query & benchmark
│   └── interactive_query.py   # Interactive CLI
│
├── tests/                      # Test suite
│   ├── unit/                  # Unit tests
│   └── integration/           # Integration tests
│
└── config/                     # Configuration files
    ├── default.yaml           # Default settings
    └── logging.yaml           # Logging config
```

## 🔧 Configuration

Configuration is managed through:

1. **Environment variables** (`.env` file)
2. **YAML config** (`config/default.yaml`)
3. **CLI flags** (where applicable)

### Key Settings

```bash
# Embedding
EMBEDDING_MODEL_NAME=nomic-ai/nomic-embed-text-v1.5
EMBEDDING_BATCH_SIZE=32

# Qdrant
QDRANT_URL=http://localhost:6333
VECTOR_DIM=768

# Collections
STANDARD_COLLECTION_NAME=squad_collection
BQ_COLLECTION_NAME=squad_collection_bq

# LLM
LLM_MODEL_NAME=llama3.2:1b
OLLAMA_BASE_URL=http://localhost:11434

# Retrieval
TOP_K=5
```

See `.env.example` for all available settings.

## 🧪 Testing

Run tests:

```bash
# All tests
poetry run pytest

# With coverage
poetry run pytest --cov=src/rag_bq --cov-report=html

# Specific test file
poetry run pytest tests/unit/test_rag.py

# Verbose
poetry run pytest -v
```

## 🔌 Adding New Retrievers

The system is designed to be extensible. To add a new retriever:

1. **Create a new retriever class** in `src/rag_bq/retrievers/`:

```python
from rag_bq.retrievers.base import BaseRetriever, RetrievalResult

class MyCustomRetriever(BaseRetriever):
    def search(self, query: str, limit: int = 5) -> List[RetrievalResult]:
        # Your implementation
        pass

    @property
    def retriever_type(self) -> str:
        return "custom"
```

2. **Use it in the RAG pipeline**:

```python
from rag_bq.rag import RAGPipeline

retriever = MyCustomRetriever(vector_store, embedder)
rag = RAGPipeline(retriever)
response = rag.query("Your question")
```

## 🔄 Adding New Embedders

To use a different embedding model:

1. **Create a new embedder class** in `src/rag_bq/embeddings/`:

```python
from rag_bq.embeddings.base import BaseEmbedder

class MyCustomEmbedder(BaseEmbedder):
    def get_text_embedding_batch(self, texts: List[str]) -> List[List[float]]:
        # Your implementation
        pass

    def get_query_embedding(self, query: str) -> List[float]:
        # Your implementation
        pass

    @property
    def embedding_dim(self) -> int:
        return 768  # Your dimension

    @property
    def model_name(self) -> str:
        return "my-model"
```

2. **Update configuration** to use your embedder.

## 📚 API Usage

Use the library programmatically:

```python
from rag_bq.data import load_squad_contexts
from rag_bq.embeddings import HuggingFaceEmbedder
from rag_bq.vector_stores import QdrantBinaryQuantizedVectorStore
from rag_bq.retrievers import BinaryQuantizedRetriever
from rag_bq.rag import RAGPipeline
from rag_bq.llm import OllamaLLM

# Load data
contexts = load_squad_contexts()

# Initialize components
embedder = HuggingFaceEmbedder()
vector_store = QdrantBinaryQuantizedVectorStore()
retriever = BinaryQuantizedRetriever(vector_store, embedder)
llm = OllamaLLM()

# Create pipeline
rag = RAGPipeline(retriever, llm)

# Query
response = rag.query("What is photosynthesis?")
print(response.answer)
```

## 🐛 Troubleshooting

### Qdrant Connection Error

```bash
# Check if Qdrant is running
curl http://localhost:6333/health

# Restart Qdrant
docker restart <qdrant-container>
```

### Ollama Not Found

```bash
# Check if Ollama is running
ollama list

# Pull the model
ollama pull llama3.2:1b
```

### Import Errors

```bash
# Reinstall dependencies
poetry install --sync
```

### Slow Embedding Generation

- Reduce `EMBEDDING_BATCH_SIZE` if running out of memory
- Use GPU if available (automatic with PyTorch)
- First run downloads models (~2GB), subsequent runs are faster

## 📈 Performance Tips

1. **Use Binary Quantization** for production queries (10-15x faster)
2. **Cache embeddings** - once generated, reuse them
3. **Adjust `TOP_K`** - fewer results = faster queries
4. **Use GPU** for embedding generation if available
5. **Tune `indexing_threshold`** in Qdrant for your data size

## 🐳 Docker Deployment

Full Docker support with orchestration for all services.

### Quick Start

```bash
# Start all services
make docker-up

# Pull Ollama model
make ollama-pull

# Build indexes in Docker
make docker-build-indexes

# Query
docker-compose exec rag-app python -m scripts.interactive_query
```

### Deployment Options

| Option | Command | Best For |
|--------|---------|----------|
| Services Only | `make docker-up` | Development (local code) |
| Full Docker | `make docker-up-prod` | Production deployment |
| Dev Mode | `make docker-up-dev` | Containerized development |

### Features

- ✅ Multi-stage Dockerfile (optimized builds)
- ✅ Docker Compose orchestration
- ✅ Volume persistence (data, models, cache)
- ✅ Health checks for all services
- ✅ GPU support ready (nvidia-docker)
- ✅ 30+ Make commands for convenience

**Complete Docker guide:** [DOCKER.md](DOCKER.md)

**Deployment summary:** [DEPLOYMENT_SUMMARY.md](DEPLOYMENT_SUMMARY.md)

## 🤝 Contributing

This is a production-ready template. Feel free to:

- Add new retriever strategies
- Integrate different vector stores (Pinecone, Weaviate, etc.)
- Support other LLMs (OpenAI, Anthropic, etc.)
- Add evaluation metrics
- Improve documentation

## 📝 License

MIT License - Feel free to use this project as a template.

## 🙏 Acknowledgments

- Built from Jupyter notebook experiment `_03_rag_binary_quantization.ipynb`
- Uses SQuAD dataset for demonstration
- Powered by Qdrant, Ollama, and HuggingFace

---

**Need help?** Check the issues or create a new one.

**Want to extend?** Fork and customize - the architecture is designed to be modular!
