FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml .
COPY symbolic_recursion/ symbolic_recursion/
RUN pip install --no-cache-dir .

EXPOSE 8080
CMD ["uvicorn", "symbolic_recursion.server:app", "--host", "0.0.0.0", "--port", "8080"]