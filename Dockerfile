FROM python:3.11-slim


RUN apt-get update && apt-get install -y --no-install-recommends \
gcc \
libc6-dev \
libffi-dev \
libpq-dev \
&& rm -rf /var/lib/apt/lists/*

WORKDIR /var/server


COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt
    
COPY . .
COPY ./templates /app/templates

EXPOSE 8000

CMD ["python3", "-m", "uvicorn", "routes.route:app", "--host", "0.0.0.0", "--port", "8000"]