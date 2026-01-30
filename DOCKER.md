# Docker Deployment Guide

Complete guide for deploying the RAG Binary Quantization system using Docker.

## 🐳 Quick Start with Docker

### Prerequisites

- Docker Engine 20.10+ or Docker Desktop
- Docker Compose 2.0+
- 8GB+ RAM available for Docker
- 20GB+ disk space

### One-Command Setup

```bash
# Start all services
make docker-up

# Pull Ollama model
make ollama-pull

# Check services are running
make services-status
```

## 📦 Docker Architecture

```
┌─────────────────────────────────────────────────┐
│                Docker Compose                    │
├─────────────────────────────────────────────────┤
│                                                  │
│  ┌──────────────┐  ┌──────────────┐            │
│  │   Qdrant     │  │   Ollama     │            │
│  │  (Vector DB) │  │    (LLM)     │            │
│  │  Port: 6333  │  │  Port: 11434 │            │
│  └──────────────┘  └──────────────┘            │
│         │                  │                     │
│         └────────┬─────────┘                     │
│                  │                               │
│         ┌────────▼─────────┐                    │
│         │   RAG App        │                    │
│         │  (Python 3.11)   │                    │
│         └──────────────────┘                    │
│                                                  │
│  Volumes:                                        │
│  - qdrant_storage (Vector DB data)              │
│  - ollama_models (LLM models)                   │
│  - hf_cache (HuggingFace cache)                 │
│  - rag_data (Application data)                  │
└─────────────────────────────────────────────────┘
```

## 🚀 Deployment Options

### Option 1: Services Only (Recommended for Development)

Run Qdrant and Ollama in Docker, use the application locally with Poetry.

```bash
# 1. Start services
make docker-up

# 2. Pull Ollama model
make ollama-pull

# 3. Check services
make services-status

# 4. Use application locally
poetry install
poetry run build-all
poetry run query-bq "Your question"
```

**Pros:**
- Fast development iteration
- Easy debugging
- Full IDE support
- Access to local GPU (if available)

**Cons:**
- Need Python environment setup

### Option 2: Full Docker Deployment (Production)

Run everything in Docker containers.

```bash
# 1. Build images
make docker-build

# 2. Start in production mode
make docker-up-prod

# 3. Pull Ollama model (inside container)
make ollama-pull

# 4. Build indexes (inside container)
make docker-build-indexes

# 5. Query
docker-compose exec rag-app python -m scripts.run_comparison query-bq "Your question"
```

**Pros:**
- Fully isolated environment
- Easy deployment
- Reproducible builds

**Cons:**
- Slower iteration
- Limited GPU access (requires nvidia-docker)

### Option 3: Development Mode

Full Docker setup with hot reload for development.

```bash
# Start in dev mode (mounts local code)
make docker-up-dev

# Access container
make docker-exec

# Inside container
poetry run pytest
poetry run build-all
```

## 📋 Docker Services

### Qdrant (Vector Database)

**Image:** `qdrant/qdrant:latest`
**Ports:** 6333 (HTTP), 6334 (gRPC)
**Volume:** `qdrant_storage` → `/qdrant/storage`

**Health check:**
```bash
curl http://localhost:6333/health
```

**UI:** http://localhost:6333/dashboard

### Ollama (LLM)

**Image:** `ollama/ollama:latest`
**Port:** 11434
**Volume:** `ollama_models` → `/root/.ollama`

**Pull models:**
```bash
# Via make
make ollama-pull

# Or directly
docker-compose exec ollama ollama pull llama3.2:1b
```

**List models:**
```bash
make ollama-list
```

**Note:** Ollama in Docker is CPU-only by default. For GPU support, see [GPU Support](#gpu-support).

### RAG Application

**Image:** Built from `Dockerfile`
**Profiles:** dev, prod, builder
**Volumes:**
- `hf_cache` → HuggingFace model cache
- `rag_data` → Application data
- `./logs` → Application logs

## 🛠️ Common Tasks

### Building Indexes

**Option A: Inside Docker**
```bash
make docker-build-indexes
```

**Option B: With local Poetry**
```bash
make docker-up
poetry run build-all
```

### Querying

**With Docker:**
```bash
docker-compose exec rag-app python -m scripts.run_comparison query-bq "Your question"
```

**With local Poetry:**
```bash
make docker-up
poetry run query-bq "Your question"
```

### Interactive Mode

**With Docker:**
```bash
docker-compose exec rag-app python -m scripts.interactive_query
```

**With local Poetry:**
```bash
make docker-up
poetry run rag-interactive
```

### Viewing Logs

```bash
# All services
make docker-logs

# Specific service
make docker-logs-qdrant
make docker-logs-ollama
make docker-logs-app
```

### Accessing Container

```bash
# Open bash in app container
make docker-exec

# Run specific command
make docker-exec CMD="poetry run pytest"
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file (copy from `.env.example`):

```bash
# For Docker deployment, use service names as hosts
QDRANT_URL=http://qdrant:6333
OLLAMA_BASE_URL=http://ollama:11434

# Other settings
EMBEDDING_BATCH_SIZE=32
TOP_K=5
LOG_LEVEL=INFO
```

### Docker Compose Overrides

Create `docker-compose.override.yml` for custom configuration:

```yaml
version: '3.8'

services:
  rag-app:
    environment:
      - LOG_LEVEL=DEBUG
    volumes:
      - ./custom_data:/app/custom_data
```

## 🎮 GPU Support

### NVIDIA GPU (for Ollama and Embeddings)

**Requirements:**
- NVIDIA GPU
- NVIDIA Docker runtime installed
- Docker Compose 1.28+

**Enable GPU in docker-compose.yml:**

Uncomment the deploy section for Ollama:

```yaml
ollama:
  image: ollama/ollama:latest
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
```

**Verify GPU access:**
```bash
docker-compose exec ollama nvidia-smi
```

## 📊 Resource Requirements

### Minimum Requirements

| Component | CPU | RAM | Disk |
|-----------|-----|-----|------|
| Qdrant | 1 core | 512MB | 2GB |
| Ollama | 2 cores | 4GB | 5GB |
| RAG App | 2 cores | 4GB | 10GB |
| **Total** | **4 cores** | **8GB** | **20GB** |

### Recommended Requirements

| Component | CPU | RAM | Disk |
|-----------|-----|-----|------|
| Qdrant | 2 cores | 2GB | 5GB |
| Ollama | 4 cores | 8GB | 10GB |
| RAG App | 4 cores | 8GB | 20GB |
| **Total** | **8 cores** | **16GB** | **40GB** |

### Adjusting Resource Limits

Edit `docker-compose.yml` to set limits:

```yaml
services:
  rag-app:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 8G
        reservations:
          cpus: '2'
          memory: 4G
```

## 🔍 Troubleshooting

### Services Not Starting

```bash
# Check logs
make docker-logs

# Check service status
make services-status

# Restart services
make docker-down
make docker-up
```

### Qdrant Connection Error

```bash
# Check Qdrant health
make qdrant-health

# Or manually
curl http://localhost:6333/health

# Restart Qdrant
docker-compose restart qdrant
```

### Ollama Model Not Found

```bash
# List available models
make ollama-list

# Pull model
make ollama-pull

# Or manually
docker-compose exec ollama ollama pull llama3.2:1b
```

### Out of Memory

**Reduce batch sizes in `.env`:**
```bash
EMBEDDING_BATCH_SIZE=16  # Default: 32
VECTOR_INGEST_BATCH_SIZE=256  # Default: 512
```

**Allocate more memory to Docker:**
- Docker Desktop → Settings → Resources → Memory → 16GB

### Slow Performance

**Causes:**
1. Running on CPU instead of GPU
2. Docker resource limits too low
3. Not enough RAM allocated

**Solutions:**
1. Enable GPU support (see [GPU Support](#gpu-support))
2. Increase Docker resource limits
3. Use binary quantized retriever (10-15x faster)

### Volume Permissions

If you get permission errors:

```bash
# Fix ownership
docker-compose exec rag-app chown -R raguser:raguser /app/data

# Or run as root temporarily
docker-compose exec -u root rag-app bash
```

## 🧹 Cleanup

### Remove Containers Only

```bash
make docker-down
```

### Remove Containers and Volumes

```bash
make docker-down-v
```

### Complete Cleanup

```bash
make docker-clean
```

This removes:
- All containers
- All volumes (data will be lost!)
- Unused images
- Build cache

## 🚢 Production Deployment

### Best Practices

1. **Use Production Profile:**
   ```bash
   make docker-up-prod
   ```

2. **Set Resource Limits:** Edit `docker-compose.yml`

3. **Configure Logging:**
   ```yaml
   services:
     rag-app:
       logging:
         driver: "json-file"
         options:
           max-size: "10m"
           max-file: "3"
   ```

4. **Use Secrets:** Don't commit `.env` files
   ```bash
   docker secret create qdrant_url ...
   ```

5. **Health Checks:** Already configured in `docker-compose.yml`

6. **Backup Volumes:** Regularly backup persistent data
   ```bash
   docker run --rm -v qdrant_storage:/data -v $(pwd):/backup \
     alpine tar czf /backup/qdrant_backup.tar.gz /data
   ```

### Orchestration (Kubernetes, Docker Swarm)

The Docker setup can be adapted for orchestration platforms.

**Kubernetes:** Convert docker-compose.yml using Kompose
```bash
kompose convert
```

**Docker Swarm:** Use docker-compose directly
```bash
docker stack deploy -c docker-compose.yml rag-stack
```

## 📚 Additional Resources

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Qdrant Docker Guide](https://qdrant.tech/documentation/guides/installation/#docker)
- [Ollama Docker Guide](https://github.com/ollama/ollama/blob/main/docs/docker.md)

## 🔗 Useful Commands Reference

| Task | Command |
|------|---------|
| Start services | `make docker-up` |
| Stop services | `make docker-down` |
| View logs | `make docker-logs` |
| Build images | `make docker-build` |
| Access container | `make docker-exec` |
| Build indexes | `make docker-build-indexes` |
| Check status | `make services-status` |
| Pull Ollama model | `make ollama-pull` |
| Clean everything | `make docker-clean` |

## 🆘 Need Help?

1. Check logs: `make docker-logs`
2. Verify services: `make services-status`
3. Review `.env` configuration
4. Check Docker resources (CPU, RAM, disk)
5. Consult main README.md

---

**Ready to deploy!** Start with `make docker-up` and follow the quick start guide above.
