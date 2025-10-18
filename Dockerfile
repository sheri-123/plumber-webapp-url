# ✅ Base Python image
FROM python:3.10-slim

# ✅ Install SQLite support
RUN apt-get update && apt-get install -y sqlite3 libsqlite3-dev && rm -rf /var/lib/apt/lists/*

# ✅ Set working directory
WORKDIR /app

# ✅ Copy all project files
COPY . /app

# ✅ Install Python dependencies
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# ✅ Collect static files (optional, Django-specific)
RUN python manage.py collectstatic --noinput

# ✅ Expose the port Fly.io uses
ENV PORT=8080
EXPOSE 8080

# ✅ Run Gunicorn server
CMD ["gunicorn", "nexplumb.wsgi:application", "--bind", "0.0.0.0:8080"]
