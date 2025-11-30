from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional

app = FastAPI()


fila = []



class ClienteEntrada(BaseModel):
    nome: str = Field(..., max_length=20)
    tipo: str = Field(..., pattern="^[NP]$")



class Cliente(BaseModel):
    posicao: int
    nome: str
    tipo: str
    data_chegada: datetime
    atendido: bool


# FUNÇÃO REORGANIZAR A FILA

def atualizar_posicoes():
    for idx, cliente in enumerate(fila):
        cliente["posicao"] = idx + 1


# GET /fila


@app.get("/fila", response_model=List[Cliente])
def get_fila():
    return fila  


# GET /fila/{id}


@app.get("/fila/{id}", response_model=Cliente)
def get_cliente(id: int):
    if id < 1 or id > len(fila):
        raise HTTPException(status_code=404, detail="Cliente não encontrado na posição indicada.")
    return fila[id - 1]


# POST /fila

@app.post("/fila", response_model=Cliente)
def add_cliente(dados: ClienteEntrada):

    novo_cliente = {
        "posicao": 0,  
        "nome": dados.nome,
        "tipo": dados.tipo,
        "data_chegada": datetime.now(),
        "atendido": False
    }

    # Clientes prioritários 
    if dados.tipo == "P":
        index = next((i for i, c in enumerate(fila) if c["tipo"] == "N" and c["atendido"] is False), len(fila))
        fila.insert(index, novo_cliente)
    else:
        fila.append(novo_cliente)

    atualizar_posicoes()
    return novo_cliente


# PUT /fila


@app.put("/fila")
def atualizar_fila():

    for cliente in fila:
        cliente["posicao"] -= 1

    # posição 0 = atendido
    for cliente in fila:
        if cliente["posicao"] == 0:
            cliente["atendido"] = True

    return {"mensagem": "Fila atualizada com sucesso."}


# DELETE /fila/{id}


@app.delete("/fila/{id}")
def remove_cliente(id: int):
    if id < 1 or id > len(fila):
        raise HTTPException(status_code=404, detail="Cliente não encontrado na posição indicada.")

    fila.pop(id - 1)
    atualizar_posicoes()

    return {"mensagem": "Cliente removido com sucesso."}
