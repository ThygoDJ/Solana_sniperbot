# Gebruik een lichte Python-base image
FROM python:3.11-slim

# Stel werkdirectory in
WORKDIR /app

# Kopieer requirements (indien je die hebt)
COPY requirements.txt .

# Installeer dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Kopieer de rest van je project
COPY . .

# Zorg dat logmap bestaat
RUN mkdir -p /app/data/logs /app/data/exports

# Start de bot bij container start
CMD ["python", "run.py"]
