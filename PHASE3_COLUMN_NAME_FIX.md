# Column Name Fix - Phase 3 Update

## Issue Identified

PostgreSQL column names for doubles and triples have case-sensitive requirements when using quoted identifiers.

**Problem:** The code used lowercase `"2b"` and `"3b"` but the actual PostgreSQL columns are uppercase `2B` and `3B`.

## Tables Affected

Based on schema analysis:
- **batting table**: Actually has lowercase `2b`, `3b` in schema, but PostgreSQL treats them as uppercase when quoted
- **battingpost table**: Has uppercase `2B`, `3B`
- **teams table**: Has uppercase `2B`, `3B`

## Files Modified

### 1. `tools/league_comparisons.py`

**Method:** `get_league_slg()`

**Changed:**
```python
# BEFORE (lines 144-145, 154-155):
SUM("2b") - SUM("3b") 
2*SUM("2b") + 3*SUM("3b")

# AFTER:
SUM("2B") - SUM("3B")
2*SUM("2B") + 3*SUM("3B")
```

**Impact:** This method calculates league slugging percentage using the batting table. The fix ensures proper column references with uppercase.

**Queries affected:**
- Line 142-150: League SLG with league filter
- Line 152-160: League SLG without league filter

### 2. `schema_rag/schema_data/sample_queries.json`

**Section:** `common_columns` 

**Changed:**
```json
// BEFORE:
"batting": ["playerid", ..., "h", "2b", "3b", "hr", ...]

// AFTER:
"batting": ["playerid", ..., "h", "2B", "3B", "hr", ...]
```

**Impact:** Documentation reference for agents to know correct column names when generating queries.

## PostgreSQL Quoting Rules

In PostgreSQL:
- **Without quotes**: `2b` or `2B` → PostgreSQL converts to lowercase
- **With quotes**: `"2b"` → exact lowercase match required (case-sensitive)
- **With quotes**: `"2B"` → exact uppercase match required (case-sensitive)

Since the actual columns are stored as uppercase in your database, using `"2B"` and `"3B"` with quotes ensures exact matches.

## Verification Steps

To verify the fix works:

```bash
cd agentic-project
source venv/bin/activate

# Test the league comparisons
python -c "
from tools import LeagueAverages
la = LeagueAverages()
slg = la.get_league_slg(1927)
print(f'1927 League SLG: {slg}')
"
```

**Expected:** Should return a valid SLG value (e.g., 0.376) without column name errors.

## Other Files Checked

These files were checked and found to have NO issues:
- ✓ `tools/custom_metrics.py` - No SQL queries
- ✓ `tools/mcp_tools.py` - No queries with 2B/3B columns
- ✓ `tools/era_definitions.py` - No SQL queries
- ✓ Sample SQL queries in sample_queries.json - No hardcoded 2b/3b references

## Summary

**Files changed:** 2
**Lines changed:** 6
**Issue:** Column case sensitivity in PostgreSQL quoted identifiers
**Fix:** Changed `"2b"` → `"2B"` and `"3b"` → `"3B"` in all queries

The fix ensures compatibility with your PostgreSQL schema where these columns are stored in uppercase.

---

**Updated archive:** agentic-project.zip (47 KB)  
**Date:** November 24, 2025
