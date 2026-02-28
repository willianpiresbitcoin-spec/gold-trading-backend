import os
import asyncio
import json
import random
from datetime import datetime
from contextlib import asynccontextmanager
from typing import Dict

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import uvicorn

# CORREÇÃO: Import corrigido
from app.config import settings

# ==================== LIFESPAN ====================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerenciamento de ciclo de vida da aplicação"""
    print("🚀 Iniciando Gold Trading Pro AI...")
    yield
    print("🛑 Desligando servidor...")

# ==================== APP ====================
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

# ==================== FUNÇÕES AUXILIARES ====================
def validate_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Valida chave de API"""
    token = credentials.credentials
    if token not in settings.API_KEYS:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return token

# ==================== IA SIMULADA (para teste) ====================
class SimulatedAI:
    async def analyze(self, market_data: Dict) -> Dict:
        """Gera sinais aleatórios para teste"""
        signal = random.choice(["BUY", "SELL", "HOLD"])
        confidence = random.uniform(0.6, 0.95)
        return {
            "signal": signal,
            "confidence": confidence,
            "details": [
                {"model": "lstm", "signal": signal, "confidence": confidence}
            ],
            "timestamp": datetime.now().isoformat()
        }

ai_engine = SimulatedAI()

# ==================== ENDPOINTS REST ====================
@app.get("/")
async def root():
    """Endpoint de saúde do sistema"""
    return {
        "name": settings.API_TITLE,
        "version": settings.API_VERSION,
        "status": "operational",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/status")
async def get_status():
    """Status detalhado do sistema"""
    return {
        "status": "online",
        "message": "API funcionando",
        "timestamp": datetime.now().isoformat()
    }

# ==================== WEBSOCKET ====================
@app.websocket("/ws/ai")
async def websocket_ai(websocket: WebSocket):
    """WebSocket para comunicação em tempo real com a IA"""
    await websocket.accept()
    print("Cliente conectado ao WebSocket")
    
    # Autenticação
    try:
        data = await websocket.receive_text()
        msg = json.loads(data)
        api_key = msg.get("api_key")
        
        if api_key not in settings.API_KEYS:
            await websocket.close(code=1008, reason="Invalid API Key")
            return
        
        await websocket.send_json({
            "type": "auth",
            "status": "ok",
            "message": "Autenticado com sucesso"
        })
        
    except Exception as e:
        print(f"Erro na autenticação: {e}")
        await websocket.close(code=1008)
        return
    
    # Loop principal de comunicação
    try:
        while True:
            # Recebe dados do cliente
            data = await websocket.receive_text()
            market_data = json.loads(data)
            
            # Análise da IA
            decision = await ai_engine.analyze(market_data)
            
            # Envia decisão
            await websocket.send_json(decision)
            
            # Pequena pausa para não sobrecarregar
            await asyncio.sleep(0.1)
            
    except WebSocketDisconnect:
        print("Cliente desconectado")
    except Exception as e:
        print(f"Erro no WebSocket: {e}")

# ==================== EXECUÇÃO ====================
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )