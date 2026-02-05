# Audit Agent
 
Audit Agent enabling human AI collaboration on auditing documents against Regulatory Compliance.

## 1. Install Dependencies Locally
We use `uv` for package management.

```bash
export PYTHONPATH=$PYTHONPATH:/path/to/your/project_root
# Create Virtual Env & Install Deps
uv venv
source .venv/bin/activate
uv sync
```

## 2. Run Locally

```bash
python audit_agent/main.py
```

## 3. Containerize and Run Locally
```bash
docker build -t audit-agent:latest .
docker run --env-file .env audit-agent:latest
```
