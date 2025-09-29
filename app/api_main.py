from fastapi import FastAPI, File, UploadFile, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import uuid
import os
import shutil
import json
import boto3
from datetime import datetime, timedelta
from typing import Dict, Any
import asyncio
from pathlib import Path

# Importa seus analisadores existentes
from detect_service import trafic_analizer
from detectPet import pet_analizer
from detectGap import gap_analizer
from utils.aws_credentials import AWSCredentials

app = FastAPI(title="Video Analysis API", version="1.0.0")

# CORS para frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configurações AWS
AWS_CONFIG = {
    "aws_access_key": AWSCredentials.AWS_ACCESS_KEY_ID,
    "aws_secret_key": AWSCredentials.AWS_SECRET_ACCESS_KEY,
    "region": "us-east-1",
    "bucket_name": "rotatoria-videos-bucket",
    "bucket_processed": "rotatoria-processed-videos-bucket",
    "bucket_reports": "rotatoria-reports"
}

# Armazena status dos jobs de processamento
processing_jobs: Dict[str, Dict[str, Any]] = {}

# Inicializa analisadores
analyzer = trafic_analizer(**AWS_CONFIG)
analyzerPet = pet_analizer(**AWS_CONFIG)
analyzerGap = gap_analizer(**AWS_CONFIG)

# Cria diretórios necessários
os.makedirs("temp", exist_ok=True)
os.makedirs("Processed", exist_ok=True)
os.makedirs("Reports", exist_ok=True)

@app.post("/upload-video/")
async def upload_video(
    file: UploadFile = File(...),
    analysis_type: int = 0,  # 0=trafego, 1=pedestres, 2=gap
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Upload de vídeo para análise
    - analysis_type: 0=tráfego, 1=pedestres, 2=gap
    """
    if not file.filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
        raise HTTPException(status_code=400, detail="Formato de vídeo não suportado")
    
    job_id = str(uuid.uuid4())
    
    # Salva arquivo temporário
    temp_path = f"temp/{job_id}_{file.filename}"
    
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao salvar arquivo: {str(e)}")
    
    # Status inicial do job
    processing_jobs[job_id] = {
        "status": "processing",
        "progress": 0,
        "analysis_type": analysis_type,
        "filename": file.filename,
        "created_at": datetime.now(),
        "video_path": temp_path,
        "result_url": None,
        "report_url": None,
        "error": None
    }
    
    # Processa em background
    background_tasks.add_task(process_video_task, job_id, temp_path, analysis_type, file.filename)
    
    return {
        "job_id": job_id,
        "status": "processing",
        "message": "Vídeo recebido e sendo processado",
        "analysis_type": ["tráfego", "pedestres", "gap"][analysis_type]
    }

@app.get("/job-status/{job_id}")
async def get_job_status(job_id: str):
    """Consulta status do processamento"""
    if job_id not in processing_jobs:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    
    job = processing_jobs[job_id].copy()
    
    # Se concluído, gera URLs pré-assinadas
    if job["status"] == "completed":
        s3_client = boto3.client(
            's3',
            region_name=AWS_CONFIG["region"],
            aws_access_key_id=AWS_CONFIG["aws_access_key"],
            aws_secret_access_key=AWS_CONFIG["aws_secret_key"]
        )
        
        # URL do vídeo processado
        if job["result_url"]:
            try:
                job["video_download_url"] = s3_client.generate_presigned_url(
                    'get_object',
                    Params={'Bucket': AWS_CONFIG["bucket_processed"], 'Key': job["result_url"]},
                    ExpiresIn=3600  # 1 hora
                )
            except Exception as e:
                job["video_download_error"] = str(e)
        
        # URL do relatório
        if job["report_url"]:
            try:
                job["report_download_url"] = s3_client.generate_presigned_url(
                    'get_object',
                    Params={'Bucket': AWS_CONFIG["bucket_reports"], 'Key': job["report_url"]},
                    ExpiresIn=3600  # 1 hora
                )
            except Exception as e:
                job["report_download_error"] = str(e)
    
    return job

@app.get("/jobs/")
async def list_jobs():
    """Lista todos os jobs"""
    return {
        "jobs": [
            {
                "job_id": job_id,
                "status": job["status"],
                "filename": job["filename"],
                "analysis_type": job["analysis_type"],
                "created_at": job["created_at"],
                "progress": job["progress"]
            }
            for job_id, job in processing_jobs.items()
        ]
    }

@app.delete("/job/{job_id}")
async def delete_job(job_id: str):
    """Remove job da lista"""
    if job_id not in processing_jobs:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    
    job = processing_jobs[job_id]
    
    # Remove arquivo temporário se existir
    if job.get("video_path") and os.path.exists(job["video_path"]):
        os.remove(job["video_path"])
    
    del processing_jobs[job_id]
    return {"message": "Job removido com sucesso"}

async def process_video_task(job_id: str, video_path: str, analysis_type: int, filename: str):
    """Processa vídeo em background"""
    try:
        # Atualiza progresso
        processing_jobs[job_id]["progress"] = 10
        
        # Prepara dados para o analisador
        video_base_name = os.path.splitext(filename)[0]
        data = {
            "id": job_id,
            "fileName": filename,
            "index": analysis_type,
            "video_path": video_path
        }
        
        processing_jobs[job_id]["progress"] = 25
        
        # Executa análise baseada no tipo
        if analysis_type == 0:
            analyzer.execute(data)
        elif analysis_type == 1:
            analyzerPet.executePet(data)
        elif analysis_type == 2:
            analyzerGap.executeGap(data)
        else:
            raise ValueError(f"Tipo de análise inválido: {analysis_type}")
        
        processing_jobs[job_id]["progress"] = 75
        
        # Paths dos resultados
        processed_video = f"Processed/{video_base_name}.mp4"
        report_csv = f"Reports/{video_base_name}.csv"
        
        # Upload para S3 (se os arquivos existirem)
        s3_video_key = None
        s3_report_key = None
        
        if os.path.exists(processed_video):
            s3_video_key = f"processed/{job_id}_{video_base_name}.mp4"
            # Aqui você faria o upload para S3
            # analyzer.s3_service.upload_processed_video(...)
        
        if os.path.exists(report_csv):
            s3_report_key = f"reports/{job_id}_{video_base_name}.csv"
            # Aqui você faria o upload para S3
            # analyzer.s3_service.upload_file(...)
        
        processing_jobs[job_id]["progress"] = 90
        
        # Finaliza job
        processing_jobs[job_id].update({
            "status": "completed",
            "progress": 100,
            "result_url": s3_video_key,
            "report_url": s3_report_key,
            "completed_at": datetime.now()
        })
        
        # Limpa arquivo temporário
        if os.path.exists(video_path):
            os.remove(video_path)
            
    except Exception as e:
        processing_jobs[job_id].update({
            "status": "failed",
            "progress": 0,
            "error": str(e),
            "failed_at": datetime.now()
        })
        
        # Limpa arquivo temporário em caso de erro
        if os.path.exists(video_path):
            os.remove(video_path)

@app.get("/health")
async def health_check():
    """Health check da API"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "active_jobs": len([j for j in processing_jobs.values() if j["status"] == "processing"])
    }

@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "message": "Video Analysis API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/upload-video/",
            "status": "/job-status/{job_id}",
            "jobs": "/jobs/",
            "health": "/health"
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "api_main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )