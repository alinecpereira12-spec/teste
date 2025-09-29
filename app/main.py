#!/usr/bin/env python3
"""
Script de inicialização da API de Análise de Vídeos
"""

import sys
import os
from pathlib import Path

# Adiciona o diretório atual ao path
sys.path.append(str(Path(__file__).parent))

from config import get_config
import uvicorn

def check_dependencies():
    """Verifica dependências essenciais"""
    try:
        import fastapi
        import uvicorn
        import boto3
        import cv2
        from ultralytics import YOLO
        print("✅ Dependências verificadas")
        return True
    except ImportError as e:
        print(f"❌ Dependência faltando: {e}")
        print("Execute: pip install -r requirements.txt")
        return False

def setup_environment():
    """Configura ambiente"""
    config = get_config()
    
    # Cria diretórios
    config.create_directories()
    print("✅ Diretórios criados")
    
    # Valida modelos
    if not config.validate_model_files():
        print("⚠️  Alguns modelos não foram encontrados, mas a API ainda funcionará")
    else:
        print("✅ Modelos validados")
    
    return config

def main():
    """Função principal"""
    print("🚀 Iniciando Video Analysis API")
    print("=" * 50)
    
    # Verifica dependências
    if not check_dependencies():
        sys.exit(1)
    
    # Configura ambiente
    config = setup_environment()
    
    print(f"🌐 Servidor será iniciado em: http://{config.API_HOST}:{config.API_PORT}")
    print("📚 Documentação disponível em: http://localhost:8000/docs")
    print("🔧 Health check: http://localhost:8000/health")
    print("\n⚡ Iniciando servidor...")
    
    try:
        # Inicia servidor
        uvicorn.run(
            "api_main:app",
            host=config.API_HOST,
            port=config.API_PORT,
            reload=config.API_RELOAD,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Servidor finalizado pelo usuário")
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()