# Deploy no Railway - Guia Rápido

## 🚀 Passos para Deploy

### 1. Preparação
```bash
# Certifique-se que todos os arquivos estão commitados
git add .
git commit -m "Preparando para deploy Railway"
git push origin main
```

### 2. Deploy no Railway
1. Acesse [railway.app](https://railway.app)
2. Faça login com GitHub
3. Clique em "New Project"
4. Selecione "Deploy from GitHub repo"
5. Escolha seu repositório
6. Railway detectará automaticamente o projeto Python

### 3. Configurar Variáveis de Ambiente
No painel do Railway, vá em **Variables** e adicione:

```
AWS_ACCESS_KEY_ID=sua_chave_aqui
AWS_SECRET_ACCESS_KEY=sua_chave_secreta_aqui
AWS_REGION=us-east-1
BUCKET_VIDEOS=rotatoria-videos-bucket
BUCKET_PROCESSED=rotatoria-processed-videos-bucket
BUCKET_REPORTS=rotatoria-reports
ENVIRONMENT=production
```

### 4. Configurações Avançadas (Opcional)
- **CPU**: 4 vCPUs (recomendado para processamento de vídeo)
- **RAM**: 8GB (mínimo para modelos YOLO)
- **Timeout**: 300s (para uploads grandes)

### 5. Verificar Deploy
Após o deploy, acesse:
- **API**: `https://seu-app.railway.app`
- **Docs**: `https://seu-app.railway.app/docs`
- **Health**: `https://seu-app.railway.app/health`

## 💰 Custos Estimados Railway
- **Starter Plan**: $5/mês (limitado)
- **Pro Plan**: $20/mês + uso
- **Processamento intensivo**: ~$0.10/hora de CPU

## ⚠️ Limitações Railway
- **Timeout**: 10 minutos máximo por request
- **Storage**: Efêmero (arquivos são perdidos no restart)
- **CPU**: Limitado comparado a instâncias dedicadas

## 🔧 Troubleshooting
- Se der erro de memória: Reduza tamanho dos modelos
- Se timeout: Implemente processamento assíncrono
- Para logs: Use `railway logs` no CLI