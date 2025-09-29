#!/bin/bash

echo "🚀 Deploy da Video Analysis API"
echo "================================"

# Verifica se Docker está instalado
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não encontrado. Instale o Docker primeiro."
    exit 1
fi

# Verifica se arquivo .env existe
if [ ! -f .env ]; then
    echo "⚠️  Arquivo .env não encontrado. Copiando .env.example..."
    cp .env.example .env
    echo "📝 Configure suas credenciais AWS no arquivo .env"
    exit 1
fi

# Build da imagem
echo "🔨 Construindo imagem Docker..."
docker-compose build

# Inicia serviços
echo "🚀 Iniciando serviços..."
docker-compose up -d

# Verifica status
echo "✅ Verificando status..."
sleep 5
docker-compose ps

echo ""
echo "🌐 API disponível em: http://localhost:8000"
echo "📚 Documentação: http://localhost:8000/docs"
echo "🔧 Health check: http://localhost:8000/health"
echo ""
echo "📊 Para monitorar logs: docker-compose logs -f"
echo "🛑 Para parar: docker-compose down"