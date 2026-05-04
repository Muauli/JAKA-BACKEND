# Gunakan base image Python yang ringan
FROM python:3.12-slim

# Instal dependensi yang diperlukan untuk PostgreSQL
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    gcc \
    netcat-traditional \
    && rm -rf /var/lib/apt/lists/*

# Tetapkan working directory di dalam container
WORKDIR /app

# Nonaktifkan buffering output agar log ditampilkan secara real-time
ENV PYTHONUNBUFFERED=1

# Salin file requirements.txt dan instal semua dependensi
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin seluruh kode proyek ke direktori kerja
COPY . .

# Tetapkan port yang akan diekspos
EXPOSE 8000

# Jalankan server Django
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]