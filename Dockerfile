FROM python:3.11-alpine


RUN apk add --no-cache gcc musl-dev libffi-dev

WORKDIR /var/server


COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt.txt


COPY flask_app.py app.py

EXPOSE 8000

CMD ["python", "app.py"]
