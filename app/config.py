import os
from pathlib import Path

class Config:
    """Configurações da aplicação"""
    
    # Diretórios
    BASE_DIR = Path(__file__).parent
    TEMP_DIR = BASE_DIR / "temp"
    PROCESSED_DIR = BASE_DIR / "Processed"
    REPORTS_DIR = BASE_DIR / "Reports"
    MODELS_DIR = BASE_DIR / "ai_models"
    
    # API
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("PORT", os.getenv("API_PORT", 8000)))  # Railway usa PORT
    API_RELOAD = os.getenv("API_RELOAD", "True").lower() == "true"
    
    # AWS
    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
    BUCKET_VIDEOS = os.getenv("BUCKET_VIDEOS", "rotatoria-videos-bucket")
    BUCKET_PROCESSED = os.getenv("BUCKET_PROCESSED", "rotatoria-processed-videos-bucket")
    BUCKET_REPORTS = os.getenv("BUCKET_REPORTS", "rotatoria-reports")
    
    # Modelos
    TRAFFIC_MODEL = MODELS_DIR / "trafego.pt"
    TRAFFIC_MODEL2 = MODELS_DIR / "trafego2.pt"
    
    # Processamento
    MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB
    ALLOWED_EXTENSIONS = {'.mp4', '.avi', '.mov', '.mkv'}
    
    # URLs pré-assinadas
    PRESIGNED_URL_EXPIRATION = 3600  # 1 hora
    
    # Limpeza automática
    CLEANUP_TEMP_FILES = True
    CLEANUP_AFTER_HOURS = 24
    
    @classmethod
    def create_directories(cls):
        """Cria diretórios necessários"""
        for directory in [cls.TEMP_DIR, cls.PROCESSED_DIR, cls.REPORTS_DIR]:
            directory.mkdir(exist_ok=True)
    
    @classmethod
    def validate_model_files(cls):
        """Valida se os modelos existem"""
        models = [cls.TRAFFIC_MODEL, cls.TRAFFIC_MODEL2]
        missing = [model for model in models if not model.exists()]
        
        if missing:
            print(f"⚠️  Modelos não encontrados: {missing}")
            return False
        return True

# Configurações específicas por ambiente
class DevelopmentConfig(Config):
    DEBUG = True
    API_RELOAD = True

class ProductionConfig(Config):
    DEBUG = False
    API_RELOAD = False
    API_HOST = "0.0.0.0"

# Seleciona configuração baseada na variável de ambiente
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

def get_config():
    """Retorna configuração baseada no ambiente"""
    env = os.getenv('ENVIRONMENT', 'default')
    return config_map.get(env, DevelopmentConfig)