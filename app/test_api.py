import requests
import time
import json

# Configuração da API
API_BASE_URL = "http://localhost:8000"

def test_upload_video():
    """Testa upload de vídeo"""
    
    # Simula upload de arquivo
    video_path = "videos/test_video.mp4"  # Substitua pelo caminho real
    
    try:
        with open(video_path, 'rb') as video_file:
            files = {'file': ('test_video.mp4', video_file, 'video/mp4')}
            data = {'analysis_type': 0}  # 0=tráfego
            
            response = requests.post(f"{API_BASE_URL}/upload-video/", files=files, data=data)
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Upload realizado com sucesso!")
                print(f"Job ID: {result['job_id']}")
                return result['job_id']
            else:
                print(f"❌ Erro no upload: {response.status_code}")
                print(response.text)
                return None
                
    except FileNotFoundError:
        print(f"❌ Arquivo não encontrado: {video_path}")
        return None
    except Exception as e:
        print(f"❌ Erro: {e}")
        return None

def check_job_status(job_id):
    """Monitora status do job"""
    print(f"\n🔄 Monitorando job: {job_id}")
    
    while True:
        try:
            response = requests.get(f"{API_BASE_URL}/job-status/{job_id}")
            
            if response.status_code == 200:
                job = response.json()
                status = job['status']
                progress = job['progress']
                
                print(f"Status: {status} | Progresso: {progress}%")
                
                if status == "completed":
                    print("✅ Processamento concluído!")
                    
                    if 'video_download_url' in job:
                        print(f"🎥 Vídeo processado: {job['video_download_url']}")
                    
                    if 'report_download_url' in job:
                        print(f"📊 Relatório: {job['report_download_url']}")
                    
                    break
                    
                elif status == "failed":
                    print(f"❌ Processamento falhou: {job.get('error', 'Erro desconhecido')}")
                    break
                
                time.sleep(2)  # Aguarda 2 segundos antes da próxima consulta
                
            else:
                print(f"❌ Erro ao consultar status: {response.status_code}")
                break
                
        except Exception as e:
            print(f"❌ Erro na consulta: {e}")
            break

def list_all_jobs():
    """Lista todos os jobs"""
    try:
        response = requests.get(f"{API_BASE_URL}/jobs/")
        
        if response.status_code == 200:
            jobs = response.json()['jobs']
            print(f"\n📋 Total de jobs: {len(jobs)}")
            
            for job in jobs:
                print(f"ID: {job['job_id'][:8]}... | Status: {job['status']} | Arquivo: {job['filename']}")
        else:
            print(f"❌ Erro ao listar jobs: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erro: {e}")

def health_check():
    """Verifica saúde da API"""
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        
        if response.status_code == 200:
            health = response.json()
            print("✅ API está funcionando!")
            print(f"Jobs ativos: {health['active_jobs']}")
            return True
        else:
            print(f"❌ API com problemas: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ API não está respondendo: {e}")
        return False

def main():
    """Função principal de teste"""
    print("🚀 Testando Video Analysis API")
    print("=" * 40)
    
    # 1. Health check
    if not health_check():
        print("❌ API não está funcionando. Inicie com: python api_main.py")
        return
    
    # 2. Lista jobs existentes
    list_all_jobs()
    
    # 3. Teste de upload (descomente se tiver um vídeo de teste)
    # job_id = test_upload_video()
    # if job_id:
    #     check_job_status(job_id)

if __name__ == "__main__":
    main()