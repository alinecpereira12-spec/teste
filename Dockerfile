FROM python:3.11-slim

# Instala dependências do sistema
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copia requirements e instala dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia código da aplicação
COPY app/ ./app/

# Cria diretórios necessários
RUN mkdir -p app/temp app/Processed app/Reports

# Expõe porta
EXPOSE 8000

# Variáveis de ambiente
ENV PYTHONPATH=/app
ENV ENVIRONMENT=production

# Comando de inicialização
CMD ["python", "app/start_api.py"]