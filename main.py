import uvicorn
import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permitir todos los orígenes
    allow_credentials=True,
    allow_methods=["*"],  # Permitir todos los métodos
    allow_headers=["*"],  # Permitir todos los encabezados
)

@app.get("/api/version")
async def version():
    return { "version":  "0.1.0" }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)