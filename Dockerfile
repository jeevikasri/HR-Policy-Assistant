FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
COPY requirements.txt .
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r requirements.txt

COPY rag.py api.py prompt_template.txt ./
COPY docs ./docs

EXPOSE 8000

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]