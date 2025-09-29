@echo off
echo 🚀 Deploy da Video Analysis API
echo ================================

REM Verifica se Docker está instalado
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker não encontrado. Instale o Docker Desktop primeiro.
    pause
    exit /b 1
)

REM Verifica se arquivo .env existe
if not exist .env (
    echo ⚠️  Arquivo .env não encontrado. Copiando .env.example...
    copy .env.example .env
    echo 📝 Configure suas credenciais AWS no arquivo .env
    pause
    exit /b 1
)

REM Build da imagem
echo 🔨 Construindo imagem Docker...
docker-compose build

REM Inicia serviços
echo 🚀 Iniciando serviços...
docker-compose up -d

REM Verifica status
echo ✅ Verificando status...
timeout /t 5 /nobreak >nul
docker-compose ps

echo.
echo 🌐 API disponível em: http://localhost:8000
echo 📚 Documentação: http://localhost:8000/docs
echo 🔧 Health check: http://localhost:8000/health
echo.
echo 📊 Para monitorar logs: docker-compose logs -f
echo 🛑 Para parar: docker-compose down
pause