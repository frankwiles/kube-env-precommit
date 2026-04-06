# kube-env-precommit

Pre-commit hook to detect and auto-fix quoted values in Kubernetes env files.

## Problem

When creating env files for Kubernetes deployments (used with kustomize, FluxCD, etc.), it's easy to accidentally add quotes around values:

```bash
# ❌ Invalid - quotes will be part of the value
VAR_ONE="something"
DEBUG="false"
API_TOKEN="ahsdkgahahfyef8yawe8fhadfjhaksdfh"
```

This causes issues because the quotes become part of the environment variable value, leading to authentication failures, configuration errors, etc.

## Solution

This pre-commit hook:
1. **Detects** quoted values in env files
2. **Auto-fixes** them by removing the outer quotes
3. **Preserves** internal quotes (e.g., JSON values, strings with quotes)

```bash
# ✅ Valid - no quotes
VAR_ONE=something
DEBUG=false
API_TOKEN=ahsdkgahahfyef8yawe8fhadfjhaksdfh
```

## Usage

### Step 1: Add the hook to your project

In your repository's `.pre-commit-config.yaml`, add:

```yaml
repos:
  - repo: https://github.com/YOUR_USERNAME/kube-env-precommit
    rev: v0.1.0  # Use the latest tag or commit SHA
    hooks:
      - id: check-env-files
        name: Check env files for quoted values
        files: \.env$  # Customize for your project
```

### Step 2: Install pre-commit and the hook

```bash
# Install pre-commit (if you haven't already)
pip install pre-commit
# or
uv pip install pre-commit

# Install the git hook
pre-commit install
```

### Step 3: Customize file patterns (optional)

The `files` regex determines which files the hook runs on. Adjust it for your project:

```yaml
# Match .env files at any level
- id: check-env-files
  files: \.env$

# Match .env files in a config/ directory
- id: check-env-files
  files: config/.*\.env$

# Match multiple patterns (e.g., .env, .env.local, .env.production)
- id: check-env-files
  files: \.env(\..+)?$

# Match env files in kustomize directories
- id: check-env-files
  files: kustomize/.*\.env$
```

### Step 4: Run the hook

The hook runs automatically on `git commit`. You can also run it manually:

```bash
# Run on all files
pre-commit run check-env-files --all-files

# Run on specific files
pre-commit run check-env-files --files config/dev.env config/prod.env
```

## What it detects

The hook finds and fixes patterns where quotes wrap the entire value:

| Pattern | Detected | Fixed |
|---------|----------|-------|
| `VAR="value"` | ✅ Yes | `VAR=value` |
| `VAR='value'` | ✅ Yes | `VAR=value` |
| `VAR=""` | ✅ Yes | `VAR=` |
| `VAR=value"with"quotes` | ❌ No | (preserved) |
| `JSON={"key":"value"}` | ❌ No | (preserved) |
| `MESSAGE=Say "Hello"` | ❌ No | (preserved) |
| `VAR=unquoted` | ❌ No | (already valid) |

## Example output

```
$ pre-commit run check-env-files --files config.env

Check env files for quoted values..............................Failed
- hook id: check-env-files
- duration: 0.05s
- exit code: 1

config.env:
  Line 2: Removed " quotes from VAR_ONE
    Before: VAR_ONE="something"
    After:  VAR_ONE=something
  Line 5: Removed " quotes from API_TOKEN
    Before: API_TOKEN="secret123"
    After:  API_TOKEN=secret123

============================================================
Fixed 2 quoted value(s) in 1 file(s)
Please review the changes and re-stage files before committing.
```

## Development

### Local development setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/kube-env-precommit
cd kube-env-precommit

# Create virtual environment and install
uv venv
source .venv/bin/activate
uv pip install -e .

# Test the hook directly
check-env path/to/file.env
```

### Testing with pre-commit locally

```bash
# Install pre-commit
uv pip install pre-commit

# Install the git hook
pre-commit install

# Run on all files
pre-commit run check-env-files --all-files
```

### Creating a test file

```bash
# Create a test env file with quoted values
cat > test.env << EOF
VAR_ONE="something"
DEBUG=false
API_TOKEN='secret123'
JSON_DATA={"key":"value"}
EOF

# Run the hook
check-env test.env

# See the fixed file
cat test.env
```

## License

MIT
