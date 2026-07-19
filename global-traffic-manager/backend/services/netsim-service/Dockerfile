FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project
COPY fixtures ./fixtures
COPY app ./app
EXPOSE 8000 50051
CMD ["uv", "run", "python", "-m", "app.main"]
