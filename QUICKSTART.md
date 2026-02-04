# Quick Start Guide

## Prerequisites Check

Before starting, ensure you have:

- [ ] Python 3.10 or 3.11 installed
- [ ] Poetry installed (`curl -sSL https://install.python-poetry.org | python3 -`)
- [ ] Docker installed (for Qdrant)
- [ ] Ollama installed (from https://ollama.ai)

## Step-by-Step Setup

### 1. Install Dependencies

```bash
# Install project dependencies
poetry install

# This will create a virtual environment and install all packages
# Takes ~2-3 minutes
```

### 2. Setup Environment

```bash
# Copy environment template
cp .env.example .env

# Default values should work, but you can edit if needed
# nano .env  # or use your preferred editor
```

### 3. Start Required Services

#### Start Qdrant (Vector Database)

```bash
# Using Docker (recommended)
docker run -d -p 6333:6333 --name qdrant qdrant/qdrant

# Verify it's running
curl http://localhost:6333/health
# Should return: {"title":"qdrant - vector search engine","version":"..."}
```

#### Start Ollama (LLM)

```bash
# Pull the model (one-time, ~1-2GB download)
ollama pull llama3.2:1b

# Verify it's running
ollama list
# Should show: llama3.2:1b

# Ollama server should auto-start, verify:
curl http://localhost:11434
# Should return: Ollama is running
```

### 4. Setup Data & Build Indexes

```bash
# Download SQuAD dataset
poetry run setup-data

# Build both indexes (Standard + Binary Quantized)
# WARNING: This takes ~30-40 minutes
# - Downloads embedding model (~2GB, one-time)
# - Generates embeddings for ~19k contexts
# - Ingests into both Qdrant collections

poetry run build-all

# OR build them separately:
# poetry run build-standard   # Build standard index only
# poetry run build-bq         # Build BQ index only
```

**Progress you'll see:**
```
Loading SQuAD dataset...
✓ Loaded 18900 unique contexts
Initializing embedder...
✓ Embedder initialized: nomic-ai/nomic-embed-text-v1.5
Generating embeddings...
Embedding data in batches: 100%|████████| 591/591 [31:09<00:00]
...
```

### 5. Test Your Setup

```bash
# Test with binary quantized retriever (fast)
poetry run query-bq "Who invented the telephone?"

# You should see:
# - Query execution
# - Generated answer
# - Execution time (~0.04s)
```

### 6. Try Different Commands

```bash
# Compare both retrievers
poetry run query-compare "What is photosynthesis?"

# Run benchmark
poetry run benchmark

# Interactive mode
poetry run rag-interactive
```

## Troubleshooting

### Qdrant Not Running

```bash
# Check status
docker ps | grep qdrant

# Restart if needed
docker restart qdrant

# Or start fresh
docker rm -f qdrant
docker run -d -p 6333:6333 --name qdrant qdrant/qdrant
```

### Ollama Not Running

```bash
# Check if model is available
ollama list

# Pull model if missing
ollama pull llama3.2:1b

# Test Ollama
ollama run llama3.2:1b "Hello"
```

### Import Errors

```bash
# Reinstall dependencies
poetry install --sync

# Or clear cache
poetry cache clear . --all
poetry install
```

### Slow Performance

**First run is always slow** because:
1. Downloads embedding model (~2GB)
2. Downloads dataset (~100MB)
3. Generates embeddings (~30 min)

**Subsequent runs are fast** because everything is cached.

**To speed up:**
- Use GPU (automatically detected by PyTorch)
- Reduce `EMBEDDING_BATCH_SIZE` in `.env` if out of memory

## What's Next?

1. **Read the full README.md** for detailed documentation
2. **Explore the code** in `src/rag_bq/`
3. **Run tests**: `poetry run pytest`
4. **Try extending** by adding new retrievers or embedders

## Common Commands Reference

| Command | Description |
|---------|-------------|
| `poetry run setup-data` | Download SQuAD dataset |
| `poetry run build-all` | Build both indexes |
| `poetry run query-bq <question>` | Query with BQ retriever |
| `poetry run query-standard <question>` | Query with standard retriever |
| `poetry run query-compare <question>` | Compare both retrievers |
| `poetry run benchmark` | Run performance benchmark |
| `poetry run rag-interactive` | Interactive query mode |
| `poetry run pytest` | Run tests |

## Time Estimates

| Task | First Time | Subsequent |
|------|------------|------------|
| Install deps | 2-3 min | - |
| Download models | 5-10 min | Cached |
| Build indexes | 30-40 min | ~5 min |
| Single query | 0.04-0.7s | Same |

---

**Need help?** Check README.md or create an issue.
