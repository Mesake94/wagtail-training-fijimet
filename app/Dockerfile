FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Create a non-root user
RUN useradd -m appuser

COPY requirements.txt .

# Install the dependencies
RUN pip install -r requirements.txt

# Copy rest of code
COPY . .

# make sure the code is owned by the appuser
RUN chown -R appuser:appuser /app

USER appuser 