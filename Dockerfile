FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY main2.py .

EXPOSE 8000

CMD [ "uvicorn", "main2:app", "--host", "0.0.0.0", "--port", "8000" ]