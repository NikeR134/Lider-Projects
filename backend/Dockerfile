FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY alembic.ini .
COPY alembic ./alembic
COPY seed.py .
RUN mkdir -p /app/storage
CMD ["sh","-c","alembic upgrade head && python seed.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
