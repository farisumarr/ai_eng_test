FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate && python manage.py runserver 0.0.0.0:8000"]


# Reference
# Writing a Dockerfile https://docs.docker.com/get-started/docker-concepts/building-images/writing-a-dockerfile/
# Docker Tutorial for Beginners (Programming with Mosh) https://www.youtube.com/watch?v=pTFZFxd4hOI
