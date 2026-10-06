FROM python:3.12-slim
WORKDIR /srv
COPY requirements-dev.txt pyproject.toml ./
COPY quote_engine ./quote_engine
RUN pip install --no-cache-dir .
CMD ["python", "-m", "quote_engine"]
