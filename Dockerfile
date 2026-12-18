FROM python:3.12-slim

WORKDIR /app
ENV PIP_DEFAULT_TIMEOUT=1800 PIP_RETRIES=10

COPY requirements-dashboard.txt .

RUN pip install --no-cache-dir -r requirements-dashboard.txt

COPY . .

WORKDIR /app/webapp
ENV PIP_DEFAULT_TIMEOUT=1800 PIP_RETRIES=10

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
