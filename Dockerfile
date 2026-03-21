FROM python:3.11-slim

RUN apk add --no-cache gcc musl-dev libffi-dev postgresql-dev

WORKDIR /var/server


COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt


RUN which uvicorn && uvicorn --version

COPY . .

EXPOSE 8000


CMD ["python", "-m", "uvicorn", "routes.route:app", "--host", "0.0.0.0", "--port", "8000"]