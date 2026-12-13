FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir pandas sqlalchemy pymssql

COPY load_data.py .

CMD ["python", "load_data.py"]