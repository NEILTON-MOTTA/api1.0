# routes/estoque.py
from fastapi import APIRouter, Depends, HTTPException,Body, Security, status,Query
from fastapi.security.api_key import APIKeyHeader
from database.conexao import get_conexao, release_conexao,get_conexao_imagem, release_conexao_imagem
from psycopg2.extras import RealDictCursor
from funcoes.hd import consultar_espaco_hd
import re
from typing import Dict, Any
from psycopg2 import errors
from fastapi.responses import Response






router = APIRouter()

# ===== Configuráveis =====
NUM_WIDTH = 6          # Quantidade de dígitos no retorno, ex.: 6 -> 000123
PREFIXO   = ""         # Se quiser, coloque algo tipo "CLI-"
# ========================


# Lê a chave do header X-API-Key (pode trocar o nome se preferir)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def validar_api_key(api_key: str = Security(api_key_header)):
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key ausente (use o header X-API-Key)."
        )

    conn = get_conexao()
    cursor = conn.cursor()
    try:
    
        cursor.execute("""
            SELECT api_codigo, api_cnpj
            FROM api_key
            WHERE api_key = %s
              AND (ativo = TRUE OR ativo IS NULL)
            LIMIT 1
        """, (api_key,))
        row = cursor.fetchone()
    finally:
        cursor.close()
        release_conexao(conn)

    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key inválida."
        )

    # Você pode retornar dados da chave para usar dentro das rotas (ex.: cnpj do integrador)
    return {"api_codigo": row[0], "api_cnpj": row[1]}

# Aplica a validação de API key em TODO o router


   
    
    
# ---------------------------------------------------------
# --- Rota 1: Relacao de backups ------------
# ---------------------------------------------------------
@router.get("/relacao_backup", dependencies=[Depends(validar_api_key)])
def get_relacao_backup():
    
    conn = get_conexao()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        cur.execute("""
        SELECT bk_data, bk_hora, bk_tamanho, bk_aviso, bk_espaco_disponivel
        FROM gerenciador_backup order by bk_data,bk_hora desc
        """, ())

        
        rows = cur.fetchall()

        if not rows:
            raise HTTPException(
                status_code=404,
                detail="nenhum backup encontrado."
            )

        resultados = []

        for registro in rows:
            
            
                   
            resultados.append({
                "Data": registro["bk_data"],
                "Hora": registro["bk_hora"],
                "Tamanho": registro["bk_tamanho"],
                "Espaco HD": registro["bk_espaco_disponivel"],
                "encontrado": True
            })

        return {
            
            "items": resultados
        }

    finally:
        cur.close()
        release_conexao(conn)


# ---------------------------------------------------------
# --- Rota 2: Espaco disponivel no HD em tempo real
# ---------------------------------------------------------
@router.get("/espaco_hd", dependencies=[Depends(validar_api_key)])
def get_espaco_hd():
    return consultar_espaco_hd()
