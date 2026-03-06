
# Stage 1: Build
FROM python:3.11-slim as builder
RUN pip install uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
# Sync dependencies to a venv
RUN uv venv .venv && uv pip sync pyproject.toml --target .venv/lib/python3.11/site-packages

# Stage 2: Runtime
FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH"
COPY audit_agent/ ./audit_agent/
ENV PYTHONPATH="${PYTHONPATH}:/app/audit_agent"
CMD ["python", "audit_agent/main.py"]