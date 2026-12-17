# Pinned, slim base image (smaller + no surprise "latest" changes)
FROM python:3.11-slim

WORKDIR /app

# Copy requirements first so this layer is cached between builds
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only the app code (tests and dev tools stay out of the image)
COPY app.py .
COPY templates/ templates/

# Do not run as root
RUN useradd --create-home appuser
USER appuser

EXPOSE 5000
CMD ["python", "app.py"]
