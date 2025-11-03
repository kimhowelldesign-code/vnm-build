# Quick Start Guide - VetNearMe Content Optimization

## Phase 1: Setup (You are here!)

### What We've Built So Far

Phase 1 has created the complete infrastructure foundation:

- ✅ Project directory structure
- ✅ Database models (SQLAlchemy)
- ✅ Vector database initialization (Pinecone)
- ✅ Python dependencies configuration
- ✅ Environment templates
- ✅ Setup automation scripts
- ✅ Basic tests

### Next Steps

#### 1. Configure Your Environment

```bash
# Copy the environment template
cp .env.example .env

# Edit .env and add your API keys
# Required keys:
#   - PINECONE_API_KEY (from https://www.pinecone.io/)
#   - OPENAI_API_KEY (from https://platform.openai.com/)
```

#### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate  # On Windows
```

#### 3. Run Setup Script

```bash
# This will install dependencies and initialize the database
python scripts/setup.py
```

The setup script will:
- Check Python version (3.9+ required)
- Install all dependencies from requirements.txt
- Initialize SQLite database
- Verify all modules can be imported
- Check API key configuration

#### 4. Initialize Pinecone

Once you have your Pinecone API key configured:

```bash
python database/init_pinecone.py
```

This creates the vector index for content similarity search.

#### 5. Verify Everything Works

```bash
# Run tests
pytest tests/ -v

# Check database
python database/models.py

# Test Pinecone connection
python database/init_pinecone.py
```

### What's Next - Phase 2

After completing Phase 1 setup, you'll move to Phase 2: Core API Development

Phase 2 will include:
- FastAPI application with endpoints
- Content management system
- Vector search implementation
- Location profiler

### Troubleshooting

**"ModuleNotFoundError: No module named 'X'"**
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

**"Pinecone API Key not found"**
```bash
# Make sure .env file exists
ls -la .env

# Check if PINECONE_API_KEY is set
grep PINECONE_API_KEY .env

# Should NOT show "your_pinecone_api_key_here"
```

**"Database file not found"**
```bash
# Initialize database
python database/models.py

# Check if database was created
ls -la database/*.db
```

### Getting Help

- **Setup Issues**: Run `python scripts/setup.py` for diagnostics
- **API Keys**: See .env.example for all required keys
- **Database Issues**: Check database/models.py for schema
- **Tests Failing**: Check tests/conftest.py for configuration

### Project Structure Overview

```
vnm-build/
├── api/                    # Will contain FastAPI app (Phase 2)
├── database/              # ✅ Database models & init scripts
│   ├── models.py          # ✅ SQLAlchemy models
│   ├── init_pinecone.py   # ✅ Pinecone setup
│   └── __init__.py        # ✅ Module exports
├── scripts/               # ✅ Utility scripts
│   └── setup.py           # ✅ Automated setup
├── tests/                 # ✅ Test suite
│   ├── conftest.py        # ✅ Test configuration
│   └── test_database.py   # ✅ Database tests
├── requirements.txt       # ✅ Python dependencies
├── .env.example          # ✅ Environment template
├── .gitignore            # ✅ Git ignore rules
└── README.md             # ✅ Project documentation
```

### Ready to Continue?

Once you've completed all steps above and everything is working:

1. ✅ Virtual environment activated
2. ✅ Dependencies installed
3. ✅ .env configured with API keys
4. ✅ Database initialized
5. ✅ Pinecone index created
6. ✅ Tests passing

**You're ready for Phase 2: Core API Development!**

The next phase will build the FastAPI application with:
- Content search endpoints
- Location profiling
- Vector similarity search
- Content storage and retrieval
