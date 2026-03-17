FROM python:3.10-slim

WORKDIR /code

COPY ./pyproject.toml /code/pyproject.toml
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir .

COPY ../AI-agents/app /code/app
COPY ../AI-agents/.env /code/.env

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
