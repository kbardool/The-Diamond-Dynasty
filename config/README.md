# Configuration Directory

This directory contains configuration files for the Baseball Analyst project.

## Setup

1. **Copy the template file:**
   ```bash
   cp config.template.yaml config.yaml
   ```

2. **Update credentials:**
   Edit `config.yaml` and replace placeholder values with your actual configuration:
   - Database credentials (username, password, host, port)
   - API keys if needed
   - Any environment-specific settings

3. **Security:**
   - `config.yaml` is gitignored and should never be committed
   - `config.template.yaml` is tracked in git and should not contain sensitive information
   - Keep your credentials secure and never share them

## Files

- **config.template.yaml** - Template configuration file (tracked in git)
- **config.yaml** - Actual configuration file (gitignored, create from template)
- ***.local.yaml** - Environment-specific overrides (gitignored)

## Environment-Specific Configurations

You can create environment-specific configuration files:

- `config.dev.yaml` - Development environment
- `config.prod.yaml` - Production environment
- `config.test.yaml` - Testing environment

To use a specific config, set the `CONFIG_ENV` environment variable:
```bash
export CONFIG_ENV=dev  # Uses config.dev.yaml
```

## Configuration Sections

### Database
PostgreSQL connection settings for the Lahman Baseball Database.

### LLM
Language model configuration (model name, temperature, etc.).

### Agents
Multi-agent system configuration including the General Manager and specialized agents (Scout, Ace, Historian).

### Schema RAG
Vector store and schema retrieval settings.

### Logging
Logging levels and output configuration.

See `config.template.yaml` for full documentation of all configuration options.
