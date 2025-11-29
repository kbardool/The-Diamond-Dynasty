# Project Reorganization Plan
## Baseball Agentic Analyst - Code Structure Improvement

**Date**: 2025-11-29
**Status**: Proposed
**Impact**: Medium-High (requires import updates across codebase)

---

## Executive Summary

This document outlines a comprehensive reorganization plan to improve the Baseball Agentic Analyst codebase structure. The current flat directory structure makes navigation difficult and doesn't follow modern Python packaging standards. The proposed reorganization will create a cleaner, more maintainable structure following industry best practices.

---

## Current State Analysis

### Directory Structure (As-Is)

```
agentic-project/
├── agents_adk/          # Agent implementations (5 files)
├── tools/               # Custom tools/metrics (4 files)
├── schema_rag/          # RAG system (2 files + data/)
├── context_management/  # Context management (1 file)
├── callbacks/           # Callbacks and plugins (2 files)
├── utils/               # EMPTY - no files
├── config/              # Configuration (1 file)
├── scripts/             # Mixed: setup, testing, examples (11 files)
├── tests/               # EMPTY - no test files
├── documentation/       # Phase guides + images (9 files)
├── archive/             # Legacy code
├── logs/                # Log files
├── notebooks/           # Jupyter notebooks
├── .vscode/             # VS Code settings
└── [root files]         # 8 markdown files + configs
```

### File Count by Directory

- **Root directory**: 13 files (8 markdown, 5 config)
- **agents_adk/**: 5 Python files
- **tools/**: 4 Python files
- **schema_rag/**: 2 Python files + schema_data/
- **context_management/**: 1 Python file
- **callbacks/**: 2 Python files
- **scripts/**: 11 mixed files (setup, test, examples)
- **documentation/**: 4 markdown files + 5 images
- **tests/**: 0 files (EMPTY)
- **utils/**: 0 files (EMPTY)

### Identified Issues

#### 1. Flat Structure (17 top-level directories)
- **Problem**: Too many directories at root level makes navigation difficult
- **Impact**: Hard to understand project organization at a glance
- **Severity**: Medium

#### 2. Empty Directories
- **Problem**: `utils/` and `tests/` exist but contain no files
- **Impact**: Confusing structure, suggests incomplete implementation
- **Severity**: Low

#### 3. Documentation Scattered
- **Problem**: Documentation in three places:
  - Root: `README.md`, `QUICKSTART.md`, `CLAUDE.md`, `VERSION_TRACKING.md`, `PHASE_4.2.00_GUIDE.md`
  - `documentation/`: Phase guides and images
  - `archive/`: Archive README
- **Impact**: Hard to find specific documentation
- **Severity**: Medium

#### 4. Scripts Not Organized
- **Problem**: `scripts/` contains mixed purposes:
  - Setup scripts (`setup_phase1.sh`, `setup_schema_rag.py`)
  - Test scripts (`test_*.py`)
  - Verification (`verify_database.py`, `connectivity_test.py`)
  - Examples (`example_adk_usage.py`)
  - Workspace config (`.code-workspace`)
- **Impact**: Unclear which script to run for which purpose
- **Severity**: Medium

#### 5. No Standard Python Package Structure
- **Problem**: Code spread across multiple top-level folders instead of unified `src/` package
- **Impact**:
  - Harder to install as a package
  - Imports are messy (`from agents_adk` vs `from tools`)
  - Doesn't follow PEP standards
- **Severity**: High

#### 6. Temp Files in Root
- **Problem**: `temp_notebook.ipynb`, `#TODO_4.3.1.txt` in root directory
- **Impact**: Cluttered root, files may be committed accidentally
- **Severity**: Low

#### 7. Configuration Scattered
- **Problem**: Config in multiple places:
  - `config/config.yaml`
  - `.env` and `.env.example`
  - `pyproject.toml`
  - `requirements.txt`
- **Impact**: Not a major issue, but could be better organized
- **Severity**: Low

#### 8. Package Definition Inconsistency
- **Problem**: `pyproject.toml` lists 6 separate packages:
  ```toml
  packages = ["agents_adk", "tools", "schema_rag", "utils", "context_management", "callbacks"]
  ```
- **Impact**: These should be subpackages of a single main package
- **Severity**: Medium

---

## Recommended Structure

### New Directory Layout (To-Be)

```
baseball-agentic-analyst/
│
├── src/                              # Source code (following src-layout)
│   ├── baseball_analyst/             # Main installable package
│   │   ├── __init__.py              # Package initialization
│   │   │
│   │   ├── agents/                   # All agent implementations
│   │   │   ├── __init__.py
│   │   │   ├── root_agent.py        # Root orchestrator
│   │   │   ├── scout_agent.py       # Batting/fielding specialist
│   │   │   ├── ace_agent.py         # Pitching specialist
│   │   │   ├── historian_agent.py   # Era context specialist
│   │   │   └── adk_tools.py         # Shared ADK tooling
│   │   │
│   │   ├── tools/                    # Custom baseball tools
│   │   │   ├── __init__.py
│   │   │   ├── custom_metrics.py    # OPS, ERA, WHIP, FIP calculators
│   │   │   ├── era_definitions.py   # Baseball era classifications
│   │   │   ├── league_comparisons.py # League comparison utilities
│   │   │   └── mcp_tools.py         # Database access via MCP
│   │   │
│   │   ├── schema_rag/               # Schema RAG system
│   │   │   ├── __init__.py
│   │   │   ├── schema_discovery.py  # Schema introspection
│   │   │   ├── schema_vectorstore.py # FAISS vector store
│   │   │   └── schema_data/         # Schema metadata JSON files
│   │   │       ├── batting.json
│   │   │       ├── pitching.json
│   │   │       └── ...
│   │   │
│   │   ├── context/                  # Context management (renamed)
│   │   │   ├── __init__.py
│   │   │   └── context_manager.py   # Conversation history manager
│   │   │
│   │   ├── callbacks/                # Callbacks and plugins
│   │   │   ├── __init__.py
│   │   │   ├── custom_callbacks.py  # Event callbacks
│   │   │   └── custom_plugins.py    # Plugin system
│   │   │
│   │   ├── config/                   # Configuration
│   │   │   ├── __init__.py
│   │   │   ├── settings.py          # Config loader/validator
│   │   │   └── config.yaml          # Main configuration file
│   │   │
│   │   └── utils/                    # Shared utilities (populate as needed)
│   │       ├── __init__.py
│   │       ├── logging.py           # Logging setup (future)
│   │       └── database.py          # DB connection helpers (future)
│   │
│   └── __init__.py
│
├── tests/                            # Test suite (mirrors src structure)
│   ├── __init__.py
│   ├── conftest.py                  # Pytest fixtures and config
│   │
│   ├── test_agents/                 # Agent tests
│   │   ├── __init__.py
│   │   ├── test_root_agent.py
│   │   ├── test_scout_agent.py
│   │   ├── test_ace_agent.py
│   │   └── test_historian_agent.py
│   │
│   ├── test_tools/                  # Tool tests
│   │   ├── __init__.py
│   │   ├── test_custom_metrics.py
│   │   ├── test_era_definitions.py
│   │   ├── test_league_comparisons.py
│   │   └── test_mcp_tools.py
│   │
│   ├── test_schema_rag/             # Schema RAG tests
│   │   ├── __init__.py
│   │   ├── test_schema_discovery.py
│   │   └── test_schema_vectorstore.py
│   │
│   ├── test_context/                # Context manager tests
│   │   ├── __init__.py
│   │   └── test_context_manager.py
│   │
│   └── integration/                 # Integration tests
│       ├── __init__.py
│       └── test_full_system.py
│
├── scripts/                          # Operational scripts (organized by purpose)
│   ├── setup/                       # Installation and initialization
│   │   ├── setup_phase1.sh         # Initial environment setup
│   │   └── setup_schema_rag.py     # Schema RAG initialization
│   │
│   ├── verify/                      # Verification and connectivity
│   │   ├── verify_database.py      # Database connection check
│   │   └── connectivity_test.py    # Quick system health check
│   │
│   └── examples/                    # Usage examples
│       ├── example_adk_usage.py    # Basic usage demonstration
│       └── example_queries.py      # Sample queries (future)
│
├── docs/                            # All documentation
│   ├── index.md                    # Documentation index/TOC
│   ├── README.md                   # Full project documentation (symlinked to root)
│   ├── QUICKSTART.md               # 5-minute getting started guide
│   │
│   ├── guides/                     # Phase and development guides
│   │   ├── PHASE_2_GUIDE.md       # Schema RAG implementation
│   │   ├── PHASE_3_GUIDE.md       # Custom tools development
│   │   ├── PHASE_4_GUIDE_ADK.md   # ADK agent implementation
│   │   └── PHASE_4.2.00_GUIDE.md  # Detailed phase 4.2 guide
│   │
│   ├── development/                # Developer documentation
│   │   ├── CLAUDE.md              # Claude Code instructions
│   │   ├── VERSION_TRACKING.md    # Version history
│   │   ├── CONTRIBUTING.md        # Contribution guidelines (future)
│   │   └── ARCHITECTURE.md        # System architecture (future)
│   │
│   ├── api/                        # API documentation (future)
│   │   ├── agents.md              # Agent API reference
│   │   ├── tools.md               # Tools API reference
│   │   └── schema_rag.md          # Schema RAG API
│   │
│   └── assets/                     # Images and diagrams
│       ├── diamond_dynasty_analyst_card_logo_1.png
│       ├── diamond_dynasty_technical_diagram_1.png
│       ├── diamond_dynasty_technical_diagram_2.png
│       ├── diamond_dynasty_technical_diagram_3.png
│       └── diamond_dynasty_technical_diagram_4.png
│
├── notebooks/                       # Jupyter notebooks
│   ├── README.md                   # Notebook index
│   ├── exploration/                # Exploratory data analysis
│   │   └── temp_notebook.ipynb    # Move temp notebook here
│   └── analysis/                   # Analytical notebooks
│       └── performance_analysis.ipynb (future)
│
├── archive/                         # Archived/deprecated code
│   ├── README.md                   # Archive documentation
│   └── legacy_agents/              # Old agent implementation
│       └── ...
│
├── logs/                            # Application logs
│   ├── .gitkeep                    # Keep directory in git
│   └── baseball_poc.log            # Runtime logs (gitignored)
│
├── .github/                         # GitHub configuration (future)
│   └── workflows/                  # CI/CD workflows
│       ├── tests.yml               # Run pytest on PR
│       ├── lint.yml                # Code quality checks
│       └── docs.yml                # Documentation deployment
│
├── .vscode/                         # VS Code settings
│   ├── settings.json               # Editor settings
│   └── launch.json                 # Debug configurations (future)
│
├── .env.example                     # Environment variable template
├── .env                             # Local environment (gitignored)
├── .gitignore                       # Git ignore rules
├── .gitattributes                   # Git attributes
├── pyproject.toml                   # Modern Python project config
├── requirements.txt                 # Locked dependencies
├── requirements.yaml                # Conda environment (if needed)
├── Makefile                         # Common commands (future)
├── README.md                        # Short readme (symlink to docs/README.md)
└── LICENSE                          # License file (add if needed)
```

---

## Benefits of Reorganization

### 1. Standard Python Package Layout
- **Follows PEP standards**: Uses `src/` layout recommended for modern Python projects
- **Easier installation**: Simple `pip install -e .` for development
- **Cleaner imports**: All imports from `baseball_analyst.*`
- **Better namespace**: Single package prevents naming conflicts

### 2. Consolidated Documentation
- **Single source of truth**: All docs in `docs/` folder
- **Logical organization**:
  - `guides/` for phase documentation
  - `development/` for contributor docs
  - `assets/` for images
  - `api/` for API reference (future)
- **Easier to maintain**: Know exactly where to put new docs

### 3. Better Script Organization
- **Clear purpose**:
  - `scripts/setup/` - Run once during installation
  - `scripts/verify/` - Check system health
  - `scripts/examples/` - Learn how to use the system
- **Easier onboarding**: New developers know which scripts to run

### 4. Test Structure Mirrors Source
- **Easy navigation**: Test path matches source path
- **Follows pytest conventions**: Standard test discovery
- **Integration tests separate**: Dedicated `integration/` folder

### 5. Cleaner Root Directory
- **Only essentials**: Config files and main README
- **No clutter**: Moved markdown files to `docs/`
- **Professional appearance**: Looks like a mature open-source project

### 6. Scalability
- **Easy to add features**: Clear place for new modules
- **Subpackage structure**: Can add `baseball_analyst.data/`, `baseball_analyst.api/`, etc.
- **Better dependency management**: Each subpackage can have its own requirements

### 7. Development Experience
- **IDE support**: Better autocomplete with proper package structure
- **Debugging**: Easier to set breakpoints in organized codebase
- **Code navigation**: Jump to definition works better

---

## Migration Plan

### Phase 1: Preparation (30 minutes)

#### 1.1 Create Backup
```bash
cd /home/kbardool/wsl-shared
git clone agentic-project agentic-project-backup
```

#### 1.2 Verify Clean Working Directory
```bash
cd agentic-project
git status
# Commit or stash any uncommitted changes
git add .
git commit -m "Pre-reorganization checkpoint"
```

#### 1.3 Create New Directory Structure
```bash
# Create src structure
mkdir -p src/baseball_analyst/{agents,tools,schema_rag,context,callbacks,config,utils}

# Create test structure
mkdir -p tests/{test_agents,test_tools,test_schema_rag,test_context,integration}

# Create docs structure
mkdir -p docs/{guides,development,api,assets}

# Create scripts structure
mkdir -p scripts/{setup,verify,examples}

# Create notebooks structure
mkdir -p notebooks/{exploration,analysis}
```

### Phase 2: Move Files with Git History (60 minutes)

#### 2.1 Move Agent Files
```bash
# Move agents_adk to src/baseball_analyst/agents/
git mv agents_adk/__init__.py src/baseball_analyst/agents/
git mv agents_adk/root_agent.py src/baseball_analyst/agents/
git mv agents_adk/scout_agent.py src/baseball_analyst/agents/
git mv agents_adk/ace_agent.py src/baseball_analyst/agents/
git mv agents_adk/historian_agent.py src/baseball_analyst/agents/
git mv agents_adk/adk_tools.py src/baseball_analyst/agents/

# Remove empty directory
rmdir agents_adk/__pycache__ 2>/dev/null || true
rmdir agents_adk
```

#### 2.2 Move Tools
```bash
git mv tools/__init__.py src/baseball_analyst/tools/
git mv tools/custom_metrics.py src/baseball_analyst/tools/
git mv tools/era_definitions.py src/baseball_analyst/tools/
git mv tools/league_comparisons.py src/baseball_analyst/tools/
git mv tools/mcp_tools.py src/baseball_analyst/tools/

rmdir tools/__pycache__ 2>/dev/null || true
rmdir tools
```

#### 2.3 Move Schema RAG
```bash
git mv schema_rag/__init__.py src/baseball_analyst/schema_rag/
git mv schema_rag/schema_discovery.py src/baseball_analyst/schema_rag/
git mv schema_rag/schema_vectorstore.py src/baseball_analyst/schema_rag/
git mv schema_rag/schema_data src/baseball_analyst/schema_rag/

rmdir schema_rag/__pycache__ 2>/dev/null || true
rmdir schema_rag
```

#### 2.4 Move Context Management
```bash
git mv context_management/__init__.py src/baseball_analyst/context/
git mv context_management/context_manager.py src/baseball_analyst/context/

rmdir context_management/__pycache__ 2>/dev/null || true
rmdir context_management
```

#### 2.5 Move Callbacks
```bash
git mv callbacks/__init__.py src/baseball_analyst/callbacks/
git mv callbacks/custom_callbacks.py src/baseball_analyst/callbacks/
git mv callbacks/custom_plugins.py src/baseball_analyst/callbacks/

rmdir callbacks/__pycache__ 2>/dev/null || true
rmdir callbacks
```

#### 2.6 Move Config
```bash
git mv config/config.yaml src/baseball_analyst/config/
touch src/baseball_analyst/config/__init__.py
rmdir config
```

#### 2.7 Remove Empty Utils
```bash
rmdir utils
```

#### 2.8 Move Documentation
```bash
# Move guides
git mv PHASE_2_GUIDE.md docs/guides/
git mv PHASE_3_GUIDE.md docs/guides/
git mv PHASE_4.2.00_GUIDE.md docs/guides/
git mv documentation/PHASE_4_GUIDE_ADK.md docs/guides/

# Move development docs
git mv CLAUDE.md docs/development/
git mv VERSION_TRACKING.md docs/development/

# Move user docs
git mv QUICKSTART.md docs/

# Move assets
git mv documentation/*.png docs/assets/
git mv documentation/*.md docs/guides/ 2>/dev/null || true

# Remove old documentation folder
rmdir documentation
```

#### 2.9 Move Scripts
```bash
# Setup scripts
git mv scripts/setup_phase1.sh scripts/setup/
git mv scripts/setup_schema_rag.py scripts/setup/

# Verification scripts
git mv scripts/verify_database.py scripts/verify/
git mv scripts/connectivity_test.py scripts/verify/

# Example scripts
git mv scripts/example_adk_usage.py scripts/examples/

# Move test scripts to tests folder
git mv scripts/test_adk_agents.py tests/integration/test_full_system.py
git mv scripts/test_custom_tools.py tests/test_tools/test_custom_metrics.py
git mv scripts/test_schema_rag.py tests/test_schema_rag/test_schema_vectorstore.py
git mv scripts/test_column_fix.py tests/test_tools/test_column_fix.py

# Remove workspace file
rm scripts/agentic-project.code-workspace 2>/dev/null || true
```

#### 2.10 Move Notebooks
```bash
git mv temp_notebook.ipynb notebooks/exploration/
```

#### 2.11 Clean Up Root Files
```bash
# Move TODO to notebooks
git mv '#TODO_4.3.1.txt' notebooks/exploration/TODO_4.3.1.txt 2>/dev/null || true
```

### Phase 3: Create New Files (30 minutes)

#### 3.1 Create Package __init__.py
```bash
cat > src/baseball_analyst/__init__.py << 'EOF'
"""
The Diamond Dynasty Analyst
A multi-agent AI system for analyzing baseball history using the Lahman Database.
"""

__version__ = "1.0.0"
__author__ = "Your Name"

from baseball_analyst.agents.root_agent import create_root_agent

__all__ = ["create_root_agent"]
EOF
```

#### 3.2 Create src/__init__.py
```bash
touch src/__init__.py
```

#### 3.3 Create Test __init__ Files
```bash
touch tests/__init__.py
touch tests/test_agents/__init__.py
touch tests/test_tools/__init__.py
touch tests/test_schema_rag/__init__.py
touch tests/test_context/__init__.py
touch tests/integration/__init__.py
```

#### 3.4 Create pytest conftest.py
```bash
cat > tests/conftest.py << 'EOF'
"""
Pytest configuration and shared fixtures for Baseball Analyst tests.
"""

import pytest
import os
from pathlib import Path

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture(scope="session")
def project_root():
    """Return the project root directory."""
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def config_file(project_root):
    """Return the path to the config file."""
    return project_root / "src" / "baseball_analyst" / "config" / "config.yaml"


@pytest.fixture
def sample_player_data():
    """Sample player data for testing."""
    return {
        "playerid": "ruthba01",
        "namefirst": "Babe",
        "namelast": "Ruth",
        "yearid": 1927
    }
EOF
```

#### 3.5 Create Config Settings Loader
```bash
cat > src/baseball_analyst/config/settings.py << 'EOF'
"""
Configuration settings loader for Baseball Analyst.
"""

import yaml
from pathlib import Path
from typing import Any, Dict


def load_config() -> Dict[str, Any]:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent / "config.yaml"

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    return config


def get_config_value(key: str, default: Any = None) -> Any:
    """Get a specific configuration value."""
    config = load_config()
    keys = key.split('.')

    value = config
    for k in keys:
        if isinstance(value, dict):
            value = value.get(k)
        else:
            return default

    return value if value is not None else default
EOF
```

#### 3.6 Update README.md
```bash
cat > README.md << 'EOF'
# The Diamond Dynasty Analyst

A multi-agent AI system for analyzing baseball history using the Lahman Database (1871-2024).

## Quick Start

```bash
# Clone and setup
git clone <repository-url>
cd baseball-agentic-analyst
./scripts/setup/setup_phase1.sh

# Activate environment
source venv/bin/activate

# Install package
pip install -e .

# Verify installation
python scripts/verify/verify_database.py
```

## Documentation

- [Quick Start Guide](docs/QUICKSTART.md) - 5-minute setup
- [Full Documentation](docs/README.md) - Complete documentation
- [Architecture](docs/development/ARCHITECTURE.md) - System design
- [Contributing](docs/development/CONTRIBUTING.md) - How to contribute

## Project Structure

```
baseball-agentic-analyst/
├── src/baseball_analyst/    # Main package
├── tests/                   # Test suite
├── scripts/                 # Operational scripts
├── docs/                    # Documentation
└── notebooks/               # Jupyter notebooks
```

## License

Proprietary

## Support

For issues and questions, see [CONTRIBUTING.md](docs/development/CONTRIBUTING.md).
EOF
```

#### 3.7 Create .gitkeep for logs
```bash
touch logs/.gitkeep
echo "*.log" >> logs/.gitignore
```

### Phase 4: Update Configuration Files (30 minutes)

#### 4.1 Update pyproject.toml
```toml
[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "baseball-analyst"
version = "1.0.0"
description = "The Diamond Dynasty Analyst - A multi-agent AI system for baseball history analysis"
readme = "README.md"
requires-python = ">=3.12"
license = {text = "Proprietary"}
authors = [
    {name = "Your Name", email = "your.email@example.com"}
]
keywords = ["baseball", "ai", "agents", "llm", "database", "analytics"]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.12",
    "Topic :: Scientific/Engineering :: Artificial Intelligence",
]

dependencies = [
    "google-adk>=0.1.0",
    "google-generativeai>=0.7.0",
    "psycopg2-binary>=2.9.9",
    "faiss-cpu>=1.7.4",
    "sentence-transformers>=2.2.0",
    "numpy>=1.24.0",
    "pandas>=2.0.0",
    "pydantic>=2.0.0",
    "pyyaml>=6.0.1",
    "python-dotenv>=1.0.0",
    "colorlog>=6.7.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-cov>=4.0.0",
    "black>=23.0.0",
    "flake8>=6.0.0",
    "mypy>=1.0.0",
]

[project.urls]
"Homepage" = "https://github.com/yourusername/baseball-analyst"
"Bug Tracker" = "https://github.com/yourusername/baseball-analyst/issues"
"Documentation" = "https://github.com/yourusername/baseball-analyst/blob/main/docs/README.md"

[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]
include = ["baseball_analyst*"]

[tool.setuptools.package-data]
baseball_analyst = ["config/*.yaml", "schema_rag/schema_data/*.json"]

[tool.black]
line-length = 100
target-version = ['py312']
include = '\.pyi?$'
extend-exclude = '''
/(
  # directories
  \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | venv
  | build
  | dist
  | archive
)/
'''

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = "-v --cov=src/baseball_analyst --cov-report=html --cov-report=term"
pythonpath = ["src"]

[tool.mypy]
python_version = "3.12"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = false
disallow_incomplete_defs = false
check_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
warn_no_return = true
follow_imports = "normal"
ignore_missing_imports = true
mypy_path = "src"
```

#### 4.2 Update .gitignore
```bash
cat >> .gitignore << 'EOF'

# Reorganization additions
temp_notebook.ipynb
notebooks/exploration/temp_*.ipynb
**/#TODO*.txt
.DS_Store
*.swp
*.swo
EOF
```

### Phase 5: Update All Imports (60-90 minutes)

#### 5.1 Find All Python Files with Imports
```bash
grep -r "from agents_adk" src/ tests/ scripts/ --include="*.py" -l
grep -r "from tools" src/ tests/ scripts/ --include="*.py" -l
grep -r "from schema_rag" src/ tests/ scripts/ --include="*.py" -l
grep -r "from context_management" src/ tests/ scripts/ --include="*.py" -l
grep -r "from callbacks" src/ tests/ scripts/ --include="*.py" -l
```

#### 5.2 Create Import Update Script
Create a script to automatically update imports:

```python
# scripts/update_imports.py
import os
import re
from pathlib import Path

IMPORT_MAPPINGS = {
    r'from agents_adk\.': 'from baseball_analyst.agents.',
    r'from tools\.': 'from baseball_analyst.tools.',
    r'from schema_rag\.': 'from baseball_analyst.schema_rag.',
    r'from context_management\.': 'from baseball_analyst.context.',
    r'from callbacks\.': 'from baseball_analyst.callbacks.',
    r'import agents_adk\.': 'import baseball_analyst.agents.',
    r'import tools\.': 'import baseball_analyst.tools.',
    r'import schema_rag\.': 'import baseball_analyst.schema_rag.',
    r'import context_management\.': 'import baseball_analyst.context.',
    r'import callbacks\.': 'import baseball_analyst.callbacks.',
}

def update_file_imports(file_path):
    """Update imports in a single file."""
    with open(file_path, 'r') as f:
        content = f.read()

    original_content = content

    for old_pattern, new_pattern in IMPORT_MAPPINGS.items():
        content = re.sub(old_pattern, new_pattern, content)

    if content != original_content:
        with open(file_path, 'w') as f:
            f.write(content)
        print(f"Updated: {file_path}")
        return True
    return False

def main():
    """Update imports in all Python files."""
    root = Path(__file__).parent.parent
    directories = ['src', 'tests', 'scripts']

    updated_count = 0
    for directory in directories:
        dir_path = root / directory
        if not dir_path.exists():
            continue

        for py_file in dir_path.rglob('*.py'):
            if update_file_imports(py_file):
                updated_count += 1

    print(f"\nTotal files updated: {updated_count}")

if __name__ == '__main__':
    main()
```

Run the script:
```bash
python scripts/update_imports.py
```

### Phase 6: Testing and Validation (30 minutes)

#### 6.1 Install Package in Development Mode
```bash
pip install -e .
```

#### 6.2 Run Import Tests
```python
# Test imports work
python -c "from baseball_analyst.agents.root_agent import create_root_agent; print('✓ Agents import')"
python -c "from baseball_analyst.tools.custom_metrics import MetricsCalculator; print('✓ Tools import')"
python -c "from baseball_analyst.schema_rag.schema_vectorstore import SchemaVectorStore; print('✓ Schema RAG import')"
python -c "from baseball_analyst.context.context_manager import ContextManager; print('✓ Context import')"
python -c "from baseball_analyst.callbacks.custom_callbacks import CustomCallbacks; print('✓ Callbacks import')"
```

#### 6.3 Run Verification Scripts
```bash
python scripts/verify/verify_database.py
python scripts/verify/connectivity_test.py
```

#### 6.4 Run Tests
```bash
pytest tests/ -v
```

### Phase 7: Documentation Updates (30 minutes)

#### 7.1 Update CLAUDE.md
Update all file paths in `docs/development/CLAUDE.md` to reflect new structure.

#### 7.2 Create Documentation Index
```bash
cat > docs/index.md << 'EOF'
# Documentation Index

## Getting Started
- [README](README.md) - Project overview
- [Quick Start](QUICKSTART.md) - 5-minute setup guide

## Development Guides
- [Phase 2 Guide](guides/PHASE_2_GUIDE.md) - Schema RAG Implementation
- [Phase 3 Guide](guides/PHASE_3_GUIDE.md) - Custom Tools Development
- [Phase 4 Guide](guides/PHASE_4_GUIDE_ADK.md) - ADK Agent Implementation
- [Phase 4.2 Guide](guides/PHASE_4.2.00_GUIDE.md) - Detailed Phase 4.2

## Developer Documentation
- [Claude Instructions](development/CLAUDE.md) - Instructions for Claude Code
- [Version Tracking](development/VERSION_TRACKING.md) - Version history
- [Contributing](development/CONTRIBUTING.md) - How to contribute
- [Architecture](development/ARCHITECTURE.md) - System architecture

## API Reference
- [Agents API](api/agents.md) - Agent interfaces and methods
- [Tools API](api/tools.md) - Tool functions and utilities
- [Schema RAG API](api/schema_rag.md) - Schema RAG system
EOF
```

### Phase 8: Commit Changes (15 minutes)

#### 8.1 Review Changes
```bash
git status
git diff --stat
```

#### 8.2 Commit in Logical Groups
```bash
# Commit directory structure
git add src/ tests/ docs/ scripts/ notebooks/
git commit -m "Reorganize: Create new package structure with src/ layout"

# Commit configuration updates
git add pyproject.toml .gitignore
git commit -m "Reorganize: Update configuration for new package structure"

# Commit documentation updates
git add README.md docs/
git commit -m "Reorganize: Update documentation for new structure"

# Commit import updates
git add -u
git commit -m "Reorganize: Update all imports to use baseball_analyst package"
```

---

## Import Update Examples

### Before Reorganization
```python
# Old imports
from agents_adk.root_agent import create_root_agent
from agents_adk.scout_agent import create_scout_agent
from tools.custom_metrics import MetricsCalculator
from schema_rag.schema_vectorstore import SchemaVectorStore
from context_management.context_manager import ContextManager
from callbacks.custom_callbacks import CustomCallbacks
```

### After Reorganization
```python
# New imports
from baseball_analyst.agents.root_agent import create_root_agent
from baseball_analyst.agents.scout_agent import create_scout_agent
from baseball_analyst.tools.custom_metrics import MetricsCalculator
from baseball_analyst.schema_rag.schema_vectorstore import SchemaVectorStore
from baseball_analyst.context.context_manager import ContextManager
from baseball_analyst.callbacks.custom_callbacks import CustomCallbacks
```

---

## File Path Updates

### Configuration Paths
```python
# Old
config_path = "config/config.yaml"

# New
from pathlib import Path
config_path = Path(__file__).parent.parent / "config" / "config.yaml"
# Or use the settings loader
from baseball_analyst.config.settings import load_config
config = load_config()
```

### Schema Data Paths
```python
# Old
schema_data_dir = "schema_rag/schema_data"

# New
from pathlib import Path
schema_data_dir = Path(__file__).parent / "schema_data"
```

---

## Rollback Plan

If issues arise during migration:

### Quick Rollback
```bash
# Restore from backup
cd /home/kbardool/wsl-shared
rm -rf agentic-project
mv agentic-project-backup agentic-project
```

### Git Rollback
```bash
# Rollback to pre-reorganization commit
git log --oneline -10  # Find the commit before reorganization
git reset --hard <commit-hash>
```

---

## Post-Reorganization Tasks

### 1. Update CI/CD (if applicable)
- Update GitHub Actions workflows
- Update test paths
- Update coverage paths

### 2. Update Development Documentation
- [ ] Update CONTRIBUTING.md with new structure
- [ ] Create ARCHITECTURE.md diagram
- [ ] Update API documentation

### 3. IDE Configuration
- [ ] Update `.vscode/settings.json` with new paths
- [ ] Configure Python path: `"python.analysis.extraPaths": ["src"]`
- [ ] Update test discovery paths

### 4. Clean Up
- [ ] Remove `__pycache__` directories: `find . -type d -name __pycache__ -exec rm -rf {} +`
- [ ] Remove `.pyc` files: `find . -type f -name "*.pyc" -delete`
- [ ] Verify no old import patterns remain: `grep -r "from agents_adk" .`

---

## Success Criteria

The reorganization is successful when:

- [ ] All files are in their new locations
- [ ] No broken imports (all Python files import successfully)
- [ ] `pip install -e .` works without errors
- [ ] Database verification scripts run successfully
- [ ] All tests pass (or are properly migrated)
- [ ] Documentation reflects new structure
- [ ] Git history is preserved
- [ ] No temp files in root directory
- [ ] Clean `git status` output

---

## Additional Recommendations

### 1. Add Makefile
Create `Makefile` for common commands:

```makefile
.PHONY: help install test format lint clean

help:
	@echo "Available commands:"
	@echo "  make install  - Install package in development mode"
	@echo "  make test     - Run tests"
	@echo "  make format   - Format code with black"
	@echo "  make lint     - Run linters"
	@echo "  make clean    - Remove build artifacts"

install:
	pip install -e ".[dev]"

test:
	pytest tests/ -v

format:
	black src/ tests/ scripts/

lint:
	flake8 src/ tests/
	mypy src/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf build/ dist/ *.egg-info
	rm -rf htmlcov/ .coverage .pytest_cache/
```

### 2. Create CONTRIBUTING.md
```markdown
# Contributing to Baseball Analyst

## Development Setup

1. Clone the repository
2. Run setup: `./scripts/setup/setup_phase1.sh`
3. Install in dev mode: `pip install -e ".[dev]"`
4. Verify: `python scripts/verify/verify_database.py`

## Code Style

- Format with Black: `make format`
- Line length: 100 characters
- Type hints encouraged

## Testing

- Run tests: `make test`
- Add tests for new features
- Maintain >80% coverage

## Pull Request Process

1. Create feature branch
2. Make changes
3. Add tests
4. Update documentation
5. Submit PR
```

### 3. GitHub Actions Workflow
Create `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.12'

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -e ".[dev]"

    - name: Run tests
      run: pytest tests/ -v --cov=src/baseball_analyst

    - name: Check formatting
      run: black --check src/ tests/
```

---

## Timeline Estimate

| Phase | Task | Estimated Time | Difficulty |
|-------|------|----------------|------------|
| 1 | Preparation | 30 min | Easy |
| 2 | Move Files | 60 min | Medium |
| 3 | Create New Files | 30 min | Easy |
| 4 | Update Configs | 30 min | Easy |
| 5 | Update Imports | 90 min | Hard |
| 6 | Testing | 30 min | Medium |
| 7 | Documentation | 30 min | Easy |
| 8 | Commit | 15 min | Easy |
| **Total** | | **~5 hours** | |

---

## Risk Assessment

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Broken imports | Medium | High | Automated import update script |
| Git history loss | Low | High | Use `git mv` for all moves |
| Config path issues | Medium | Medium | Use Path objects, not strings |
| Missing files | Low | High | Comprehensive checklist |
| Test failures | Medium | Medium | Run tests frequently during migration |

---

## Questions & Decisions

### Q: Should we move to `src/` layout or keep flat?
**A**: Use `src/` layout - it's the modern Python standard and prevents import issues.

### Q: Should we rename `context_management` to `context`?
**A**: Yes - shorter, clearer, follows Python naming conventions.

### Q: What to do with empty `utils/` folder?
**A**: Keep it in new structure but populate with actual utilities (logging, database helpers).

### Q: Should we keep `archive/` in the reorganized structure?
**A**: Yes - it's useful for reference and doesn't clutter the main structure.

### Q: How to handle `notebooks/`?
**A**: Organize into `exploration/` and `analysis/` subdirectories. Move temp notebook there.

---

## Approval and Sign-off

**Prepared by**: Claude Code
**Date**: 2025-11-29
**Status**: Awaiting Approval

**Approved by**: _________________
**Date**: _________________

**Notes**:
