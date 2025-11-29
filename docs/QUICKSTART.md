# Quick Start Guide - Phase 1

## Setup in 5 Minutes

### Step 1: Extract and Navigate
```bash
# Extract the agentic-project folder to your desired location
cd /path/to/agentic-project
```

### Step 2: Run Setup Script
```bash
chmod +x scripts/setup_phase1.sh
./scripts/setup_phase1.sh
```

### Step 3: Configure Credentials
```bash
# Copy environment template
cp .env.example .env

# Edit with your credentials
nano .env
```

Add:
- Your Google API key
- Your PostgreSQL username and password

### Step 4: Update Config
```bash
nano config/config.yaml
```

Update the database section with your credentials.

### Step 5: Verify Database
```bash
source venv/bin/activate
python scripts/verify_database.py
```

## If Everything Works

You should see:
```
✓ All verification checks passed!
```

## Next Steps

Proceed to Phase 2: Schema RAG Implementation

## Need Help?

See README.md for detailed troubleshooting
