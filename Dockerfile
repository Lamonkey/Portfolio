FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY src/ /app/

# Collect static files into Portfolio/staticfiles (served by WhiteNoise).
# Dummy env only so settings import; nothing here talks to a database.
RUN SECRET_KEY=build-only DATABASE_URL=sqlite:////tmp/build.sqlite3 \
    python manage.py collectstatic --noinput

# Expose port
EXPOSE 8000

# Run the application
# ASGI app (Django + /mcp), same as the Procfile
CMD ["python", "-m", "uvicorn", "Portfolio.asgi:application", "--host", "0.0.0.0", "--port", "8000"]


