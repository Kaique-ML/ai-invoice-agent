<<<<<<< HEAD
"""FastAPI API para o sistema multi-agente."""
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
import uuid
import asyncio

app = FastAPI(title="Multi-Agent Research System")

tasks_store: dict = {}


class ResearchRequest(BaseModel):
    topic: str
    depth: str = "standard"


@app.post("/research")
async def start_research(req: ResearchRequest, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())
    tasks_store[task_id] = {"status": "processing", "result": None}
    background_tasks.add_task(_run_research, task_id, req.topic, req.depth)
    return {"task_id": task_id, "status": "processing", "estimated_time_seconds": 240}


@app.get("/research/{task_id}")
async def get_research(task_id: str):
    if task_id not in tasks_store:
        return {"error": "Task não encontrada"}
    return {"task_id": task_id, **tasks_store[task_id]}


async def _run_research(task_id: str, topic: str, depth: str):
    try:
        from crew.research_crew import ResearchCrew
        crew = ResearchCrew(topic=topic, depth=depth)
        result = crew.run()
        tasks_store[task_id] = {"status": "completed", "result": str(result)}
    except Exception as e:
        tasks_store[task_id] = {"status": "failed", "error": str(e)}
=======
"""FastAPI para extração automática de Notas Fiscais."""
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import fitz  # PyMuPDF
import base64
import openai
import json
import os
import re
from datetime import datetime

app = FastAPI(title="AI Invoice Agent", version="1.0.0")
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

EXTRACTION_PROMPT = """Analise esta nota fiscal e extraia os dados no formato JSON abaixo.
Retorne APENAS o JSON, sem markdown.

{
  "cnpj_emitente": "XX.XXX.XXX/XXXX-XX",
  "razao_social_emitente": "...",
  "cnpj_destinatario": "XX.XXX.XXX/XXXX-XX",
  "razao_social_destinatario": "...",
  "numero_nf": "...",
  "data_emissao": "YYYY-MM-DD",
  "chave_acesso": "...",
  "valor_total": 0.00,
  "base_calculo_icms": 0.00,
  "valor_icms": 0.00,
  "valor_pis": 0.00,
  "valor_cofins": 0.00,
  "itens": [
    {"descricao": "...", "quantidade": 0, "valor_unitario": 0.00, "valor_total": 0.00}
  ]
}"""


class InvoiceData(BaseModel):
    cnpj_emitente: str
    razao_social_emitente: str
    cnpj_destinatario: str | None = None
    razao_social_destinatario: str | None = None
    numero_nf: str | None = None
    data_emissao: str | None = None
    chave_acesso: str | None = None
    valor_total: float
    itens: list[dict] = []
    impostos: dict = {}


@app.post("/invoices/process", response_model=InvoiceData)
async def process_invoice(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Apenas PDFs são aceitos")

    content = await file.read()
    pdf = fitz.open(stream=content, filetype="pdf")
    page = pdf[0]
    pix = page.get_pixmap(dpi=200)
    img_bytes = pix.tobytes("png")
    img_b64 = base64.b64encode(img_bytes).decode()

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": EXTRACTION_PROMPT},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
            ],
        }],
        max_tokens=2000,
    )

    raw = response.choices[0].message.content
    data = json.loads(raw)
    return InvoiceData(**data)


@app.get("/health")
def health():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}
>>>>>>> 3ad082a (inicializar estrutura do projeto e configuração docker)
