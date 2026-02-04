# Docker Deployment Summary

Complete Docker deployment files have been added to make the project production-ready and easy to deploy.

## 📦 Files Added

| File | Purpose |
|------|---------|
| `Dockerfile` | Multi-stage build for the application |
| `docker-compose.yml` | Orchestrates all services (Qdrant, Ollama, App) |
| `.dockerignore` | Excludes unnecessary files from Docker build |
| `Makefile` | Convenience commands for common tasks |
| `DOCKER.md` | Comprehensive Docker deployment guide |
| `.env.docker` | Docker-specific environment configuration |

## 🏗️ Docker Architecture

### Multi-Stage Dockerfile

The `Dockerfile` includes **5 stages**:

1. **base** - Base image with Python 3.11 and Poetry
2. **dependencies** - Production dependencies installed
3. **development** - Dev dependencies for development
4. **production** - Optimized production image (non-root user)
5. **builder** - Special stage for building indexes

**Features:**
- ✅ Multi-stage build (smaller production image)
- ✅ Non-root user for security
- ✅ Health checks
- ✅ Separate dev/prod stages
- ✅ Volume mounts for persistence

### Docker Compose Services

**Three services orchestrated:**

1. **qdrant** - Vector database
   - Port: 6333 (HTTP), 6334 (gRPC)
   - Health checks enabled
   - Persistent volume for data

2. **ollama** - LLM service
   - Port: 11434
   - Persistent volume for models
   - Optional GPU support

3. **rag-app** - Main application
   - Three profiles: dev, prod, builder
   - Mounts: code, data, logs, cache
   - Depends on Qdrant and Ollama

**Features:**
- ✅ Service orchestration with dependencies
- ✅ Health checks for all services
- ✅ Volume persistence
- ✅ Network isolation
- ✅ Multiple deployment profiles
- ✅ GPU support ready (nvidia-docker)

## 🚀 Deployment Options

### Option 1: Services Only (Recommended)

Use Docker for Qdrant and Ollama, run app locally:

```bash
# Start services
make docker-up

# Pull Ollama model
make ollama-pull

# Use app locally
poetry run build-all
poetry run query-bq "Your question"
```

**Best for:** Development, full IDE support, local GPU access

### Option 2: Full Docker

Everything in containers:

```bash
# Build and start
make docker-build
make docker-up-prod

# Pull model and build indexes
make ollama-pull
make docker-build-indexes

# Query
docker-compose exec rag-app python -m scripts.run_comparison query-bq "test"
```

**Best for:** Production deployment, reproducible environments

### Option 3: Development Mode

Full Docker with hot reload:

```bash
# Start with code mounting
make docker-up-dev

# Access container
make docker-exec

# Develop inside container
poetry run pytest
```

**Best for:** Containerized development, testing Docker setup

## 🛠️ Makefile Commands

The `Makefile` provides **30+ commands** organized into categories:

### General
- `make help` - Show all commands
- `make install` - Install dependencies
- `make test` - Run tests
- `make lint` - Run linters
- `make format` - Format code
- `make clean` - Clean up cache

### Application
- `make setup` - Download data
- `make build-indexes` - Build both indexes
- `make query Q="..."` - Query with BQ
- `make query-compare Q="..."` - Compare both
- `make benchmark` - Run benchmark
- `make interactive` - Interactive mode

### Docker
- `make docker-build` - Build images
- `make docker-up` - Start services
- `make docker-down` - Stop services
- `make docker-logs` - View logs
- `make docker-exec` - Access container
- `make docker-build-indexes` - Build in container
- `make docker-clean` - Clean everything

### Services
- `make ollama-pull` - Pull Ollama model
- `make ollama-list` - List models
- `make qdrant-health` - Check Qdrant
- `make services-status` - Check all services

### Quick Start
- `make quickstart` - Complete setup (install + services + data)

## 📋 Quick Start Guide

### 1. Choose Deployment Method

**For Development:**
```bash
# Start services only
make docker-up
make ollama-pull

# Use Poetry locally
poetry install
poetry run build-all
poetry run interactive
```

**For Production:**
```bash
# Full Docker deployment
make docker-build
make docker-up-prod
make ollama-pull
make docker-build-indexes

# Query
docker-compose exec rag-app python -m scripts.interactive_query
```

**Complete Automated Setup:**
```bash
# One command for everything
make quickstart
# Then: make build-indexes
# Then: make interactive
```

### 2. Verify Services

```bash
# Check all services
make services-status

# Should show:
# Qdrant: ✓ Running
# Ollama: ✓ Running
```

### 3. Build Indexes

```bash
# With Poetry (recommended for first time)
make build-indexes

# Or in Docker
make docker-build-indexes
```

### 4. Query

```bash
# Single query
make query Q="Who invented the telephone?"

# Compare both retrievers
make query-compare Q="What is photosynthesis?"

# Interactive mode
make interactive

# Benchmark
make benchmark
```

## 🔧 Configuration

### For Local Development

Use `.env`:
```bash
cp .env.example .env
# Uses localhost URLs
```

### For Docker Deployment

Use `.env.docker`:
```bash
cp .env.docker .env
# Uses service names (qdrant, ollama)
```

### Key Differences

| Setting | Local | Docker |
|---------|-------|--------|
| QDRANT_URL | http://localhost:6333 | http://qdrant:6333 |
| OLLAMA_BASE_URL | http://localhost:11434 | http://ollama:11434 |
| EMBEDDING_CACHE_DIR | ./hf_cache | /app/hf_cache |

## 📊 Resource Requirements

### Minimum (CPU-only)
- **CPU:** 4 cores
- **RAM:** 8GB
- **Disk:** 20GB

### Recommended
- **CPU:** 8 cores
- **RAM:** 16GB
- **Disk:** 40GB

### With GPU
- **GPU:** NVIDIA GPU with 8GB+ VRAM
- **Driver:** NVIDIA Docker runtime
- **Models:** Can use larger Ollama models

## 🎮 GPU Support

To enable GPU support for Ollama:

1. **Install NVIDIA Docker runtime**
   ```bash
   # Ubuntu/Debian
   distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
   curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
   curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
     sudo tee /etc/apt/sources.list.d/nvidia-docker.list
   sudo apt-get update && sudo apt-get install -y nvidia-docker2
   sudo systemctl restart docker
   ```

2. **Uncomment GPU config in docker-compose.yml**
   ```yaml
   ollama:
     deploy:
       resources:
         reservations:
           devices:
             - driver: nvidia
               count: 1
               capabilities: [gpu]
   ```

3. **Restart services**
   ```bash
   make docker-down
   make docker-up
   ```

## 🐛 Troubleshooting

### Services Not Starting

```bash
# Check logs
make docker-logs

# Check status
make services-status

# Restart
make docker-down
make docker-up
```

### Out of Memory

1. Allocate more memory to Docker (Docker Desktop → Resources)
2. Reduce batch sizes in `.env`:
   ```
   EMBEDDING_BATCH_SIZE=16
   VECTOR_INGEST_BATCH_SIZE=256
   ```

### Slow Performance

1. Use GPU (see GPU Support)
2. Increase Docker CPU/RAM allocation
3. Use binary quantized retriever (10-15x faster)

### Cannot Connect to Qdrant/Ollama

1. Check services are running: `make services-status`
2. Check correct URLs in `.env`
3. Verify network: `docker network ls`

## 🧪 Testing Docker Setup

```bash
# Start services
make docker-up

# Verify connectivity
make qdrant-health
curl http://localhost:11434

# Test with small query
make query Q="test"
```

## 🚀 Production Deployment

### Checklist

- [ ] Use production profile: `make docker-up-prod`
- [ ] Set resource limits in `docker-compose.yml`
- [ ] Configure proper logging
- [ ] Enable health checks (already configured)
- [ ] Set up volume backups
- [ ] Use secrets for sensitive data
- [ ] Monitor resource usage
- [ ] Set up reverse proxy (nginx/traefik)
- [ ] Enable HTTPS
- [ ] Configure firewall rules

### Backup Volumes

```bash
# Backup Qdrant data
docker run --rm \
  -v qdrant_storage:/data \
  -v $(pwd)/backups:/backup \
  alpine tar czf /backup/qdrant-$(date +%Y%m%d).tar.gz /data

# Backup embeddings cache
docker run --rm \
  -v hf_cache:/data \
  -v $(pwd)/backups:/backup \
  alpine tar czf /backup/hf-cache-$(date +%Y%m%d).tar.gz /data
```

### Monitoring

Use Docker's built-in monitoring:

```bash
# Resource usage
docker stats

# Service status
docker-compose ps

# Logs
make docker-logs
```

## 📚 Documentation

| Document | Description |
|----------|-------------|
| `DOCKER.md` | Complete Docker deployment guide |
| `README.md` | Main project documentation |
| `QUICKSTART.md` | Quick setup guide |
| `Makefile` | Self-documented commands (`make help`) |

## 🎯 Next Steps

1. **Read `DOCKER.md`** - Comprehensive Docker guide
2. **Choose deployment method** - Local services or full Docker
3. **Run `make quickstart`** - Automated setup
4. **Build indexes** - `make build-indexes` (~30 min)
5. **Start querying** - `make interactive`

## ✅ Benefits of Docker Deployment

1. **Reproducible** - Same environment everywhere
2. **Isolated** - No conflicts with system packages
3. **Portable** - Deploy anywhere Docker runs
4. **Scalable** - Easy to scale with orchestration
5. **Production-Ready** - Health checks, logging, monitoring
6. **Easy Setup** - One command to start everything
7. **Version Control** - Infrastructure as code

---

**Ready to deploy!** Start with `make docker-up` or `make quickstart`.

For detailed instructions, see `DOCKER.md`.
