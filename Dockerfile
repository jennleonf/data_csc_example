# Use official Python 3.12.9 slim base image
FROM python:3.12.9-slim

# Avoid writing .pyc files to disk and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POETRY_VERSION=1.8.2 \
    POETRY_HOME="/opt/poetry" \
    POETRY_VIRTUALENVS_CREATE=false

# Install curl and poetry
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && curl -sSL https://install.python-poetry.org | python3 - \
    && apt-get purge -y --auto-remove curl \
    && rm -rf /var/lib/apt/lists/*

# Add Poetry to PATH
ENV PATH="$POETRY_HOME/bin:$PATH"

# Set working directory inside container
WORKDIR /app

# Copy dependency definition files first for optimal layer caching
COPY pyproject.toml poetry.lock* ./

# Install project dependencies without dev dependencies
RUN poetry install --no-root --only main

# Copy source code, SQL queries, and project assets
COPY src/ ./src/
COPY sql/ ./sql/
COPY README.md ./

# Create data output directory
RUN mkdir -p data

# Default command to run the CDC ETL pipeline
CMD ["python", "-m", "data_cdc"]