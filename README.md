<table>
  <tr>
    <td width="50%">
      <h1>The Diamond Dynasty Analyst</h1>
      <h3>Baseball Agentic AI Proof of Concept</h3>
      <p>
      The Diamond Dynasty Analyst is a multi-agent AI system that orchestrates specialized baseball experts to answer complex historical queries by combining RAG-powered database understanding, grounded statistical retrieval, and era-aware contextual analysis across 150 years of Major League Baseball data.
      </P>
    </td>
    <td width="50%">
      <img src="./docs/assets/diamond_dynasty_analyst_card_logo_1.png" width="45%" alt="Logo"/>
    </td>
  </tr>
</table>



## Overview
<table>
  <tr>
    <td width="50%">
      <h3>Diamond Dynasty Analyst</h3>
      <p>A multi-agent AI system that orchestrates specialized baseball experts to answer complex queries across 150 years of MLB history.</p>
      <ul>
        <li>RAG-Powered SQL Generation</li>
        <li>Grounded Statistics</li>
        <li>Era-Aware Analysis</li>
      </ul>
    </p>The Diamond Dynasty Analyst uses a Hub-and-Spoke architecture with:</p>
    <ul>
        <li> Root Agent ("The General Manager"): Orchestrates queries and synthesizes responses</li>
        <li> Scout Agent: Analyzes batting and fielding statistics</li>
        <li> Ace Agent: Analyzes pitching performance</li>
        <li> Historian Agent: Provides era context and advanced analytics</li>
    </ul>
    </td>
    <td width="50%">
      <img src="./docs/assets/diamond_dynasty_technical_diagram_4.png" width="100%" />
    </td>
  </tr>
</table>

## Technology Stack

- **LLM**: Gemini 2.0 Flash
- **Framework**: Google Agent Development Kit (ADK)
- **Database**: PostgreSQL 18 (Lahman Baseball Database)
- **Vector DB**: FAISS (for Schema RAG)
- **Language**: Python 3.11+

> **Note**: This project recently underwent a reorganization to follow modern Python packaging standards. See [REORGANIZATION_PLAN.md](REORGANIZATION_PLAN.md) for details.
 
## Phase 1: Foundation Setup


### Prerequisites

- Python 3.11 or higher
- PostgreSQL 18 with Lahman Database installed
- MCP Toolbox for PostgreSQL (already configured)
- Git (for version control)

### Installation Steps

#### 1. Navigate to Project Directory

```bash
cd agentic-project
```

#### 2. Run Setup Script

```bash
./scripts/setup/setup_phase1.sh
```

This script will:
- Verify Python 3.12+ is installed
- Create a virtual environment
- Install all required dependencies

#### 3. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your credentials
nano .env  # or use your preferred editor
```

Required variables:
- `GOOGLE_API_KEY`: Your Google AI API key
- `DB_USER`: Your PostgreSQL username
- `DB_PASSWORD`: Your PostgreSQL password

#### 4. Update Configuration

Edit `src/baseball_analyst/config/config.yaml` and update the database section:

```yaml
database:
  host: "localhost"
  port: 5432
  dbname: "baseball"
  user: "your_actual_username"
  password: "your_actual_password"
```

#### 5. Verify Database Connection

```bash
# Activate virtual environment if not already active
source venv/bin/activate

# Run verification script
python scripts/verify/verify_database.py
```

This will verify:
- Database connection works
- All 11 required tables are accessible
- Basic queries can be executed

### Expected Output

If everything is configured correctly, you should see:

```
============================================================
Database Verification Script
The Diamond Dynasty Analyst - Phase 1
============================================================

[1/4] Loading configuration...
✓ Configuration loaded
    Database: baseball
    Host: localhost:5432

[2/4] Testing database connection...
✓ Connection successful

[3/4] Checking required tables...
✓ All 11 required tables found
    ✓ people
    ✓ batting
    ✓ pitching
    ✓ fielding
    ✓ teams
    ✓ salaries
    ✓ awardsplayers
    ✓ allstarfull
    ✓ seriespost
    ✓ battingpost
    ✓ pitchingpost

[4/4] Testing database query...
✓ Query successful - Found XX,XXX players in database

============================================================
✓ All verification checks passed!
============================================================

Your database is properly configured and ready for use.
You can now proceed to Phase 2: Schema RAG Implementation
```

## Project Structure

```
baseball-analyst/
├── src/baseball_analyst/        # Main package (installable)
│   ├── agents/                  # Agent implementations
│   ├── tools/                   # Custom baseball metrics
│   ├── schema_rag/              # Schema RAG system
│   ├── context/                 # Context management
│   ├── callbacks/               # Callbacks and plugins
│   ├── config/                  # Configuration files
│   └── utils/                   # Shared utilities
├── tests/                       # Test suite (mirrors src)
│   ├── test_agents/
│   ├── test_tools/
│   ├── test_schema_rag/
│   ├── test_context/
│   └── integration/
├── scripts/                     # Operational scripts
│   ├── setup/                   # Installation scripts
│   ├── verify/                  # Verification scripts
│   └── examples/                # Usage examples
├── docs/                        # Documentation
│   ├── guides/                  # Phase guides
│   ├── development/             # Developer docs
│   └── assets/                  # Images and diagrams
├── notebooks/                   # Jupyter notebooks
│   ├── exploration/
│   └── analysis/
├── archive/                     # Archived code
├── logs/                        # Log files
├── .env                         # Environment variables
├── .env.example                # Environment template
├── requirements.txt            # Python dependencies
├── pyproject.toml              # Modern Python config
└── README.md                   # This file
```

## Project Management

### pyproject.toml

The project includes a modern `pyproject.toml` file that provides:

- **Project Metadata**: Name, version, description, and author information
- **Dependency Management**: All dependencies listed with version constraints
- **Build Configuration**: Standard Python package build system
- **Tool Configuration**: Settings for development tools (black, pytest, mypy)
- **Optional Dependencies**: Development tools can be installed with `pip install -e ".[dev]"`

#### Installing the Project

You can install the project in editable mode using:

```bash
pip install -e .
```

This allows you to import the modules from anywhere:

```python
from baseball_analyst.agents.root_agent import create_root_agent
from baseball_analyst.tools.custom_metrics import MetricsCalculator
```

#### Alternative to requirements.txt

While we provide both `requirements.txt` and `pyproject.toml`, you can use either:

- **Using requirements.txt**: `pip install -r requirements.txt` (traditional approach)
- **Using pyproject.toml**: `pip install -e .` (modern approach)

Both methods install the same dependencies.

## Configuration

All system behavior is controlled through `src/baseball_analyst/config/config.yaml`:

### Key Configuration Sections

- **LLM**: Model settings (Gemini 2.0 Flash)
- **Database**: PostgreSQL connection parameters
- **Agents**: Timeout and table access restrictions
- **Context Management**: Compaction triggers and aggregation settings
- **Memory**: Conversation turn history (3 turns)
- **Logging**: Log levels and output destinations
- **Schema RAG**: Vector store and embedding settings

### Adjustable Parameters

- `agents.sub_agent_timeout`: 30 seconds (configurable)
- `context_management.compaction_triggers.max_tokens_threshold`: 10,000
- `context_management.compaction_triggers.max_rows_threshold`: 200
- `memory.conversation_turns`: 3
- `logging.log_level`: INFO (DEBUG, INFO, ERROR)

## Troubleshooting

### Python Version Issues

If you see "Python 3.11+ is required":
```bash
# Check your Python version
python3 --version

# If you have multiple versions, specify 3.11+
python3.11 -m venv venv
```

### Database Connection Fails

1. Verify PostgreSQL is running:
```bash
sudo systemctl status postgresql
```

2. Check credentials in `src/baseball_analyst/config/config.yaml`

3. Ensure your user has access to the baseball database:
```bash
psql -U your_username -d baseball -c "\dt"
```

### Missing Tables

If verification reports missing tables, ensure the Lahman Database is fully loaded. The POC requires these 11 tables:
- people, batting, pitching, fielding, teams
- salaries, awardsplayers, allstarfull
- seriespost, battingpost, pitchingpost

### Import Errors

If you get import errors after running setup:
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

## Next Steps

After completing Phase 1:

1. ✅ Phase 1 - Foundation setup complete
2. ✅ Phase 2 - Schema RAG Implementation
3. ✅ Phase 3 - Custom Tools Development
4. ✅ Phase 4 - Root and Sub-Agent Implementation
5. ✅ Phase 5 - Root Agent and Orchestration


4. ✅⏭️ Phase 4 - Sub-Agent Implementation


## Support

For issues or questions:
1. Check this README's troubleshooting section
2. Review the documentation in [docs/](docs/)
3. See the reorganization plan: [REORGANIZATION_PLAN.md](REORGANIZATION_PLAN.md)
4. Verify your configuration in `src/baseball_analyst/config/config.yaml`

## License

This is a proof-of-concept project for demonstration purposes.

---

**The Diamond Dynasty Analyst** - Version 4.5.0
*Bringing Baseball History to Life with AI*
