FROM python:3.11-slim

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

# Crear directorio de trabajo
WORKDIR /app

# Copiar archivos de requisitos
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Instalar navegadores de Playwright
RUN playwright install chromium
RUN playwright install-deps chromium

# Copiar código de la aplicación
COPY . .

# Crear directorios necesarios
RUN mkdir -p evidence reports logs

# Variables de entorno
ENV PYTHONUNBUFFERED=1
ENV SSO_EMAIL=""
ENV SSO_PASSWORD=""

# Comando por defecto
ENTRYPOINT ["python", "main.py"]
