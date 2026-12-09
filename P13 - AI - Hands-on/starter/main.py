import os
from typing import Literal
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError

load_dotenv()
MODE = os.environ.get("LLM_MODE", "tiruan")
BASE = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("LLM_MODEL", "llama3.2")
KUNCI = os.environ.get("LLM_API_KEY", "")

app = FastAPI(title="API Ringkas")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])


# TODO 1: model masukan dan keluaran
class TeksIn(BaseModel):
    teks: str = Field(min_length=50, max_length=4800)  # 4000 + 100 * A, A = 8


class Ringkasan(BaseModel):
    poin: list[str] = Field(min_length=1, max_length=3)
    kategori: Literal["akademik", "kegiatan", "beasiswa", "lainnya"]


SISTEM = """Kamu meringkas pengumuman kampus untuk mahasiswa.
Balas HANYA JSON: {"poin": [maks 3 kalimat], "kategori": salah satu dari akademik, kegiatan, beasiswa, lainnya}. Jangan menambah fakta."""


# TODO 2: memanggil model
async def tanya_llm(sistem: str, isi: str) -> str:
    async with httpx.AsyncClient(timeout=60) as c:
        r = await c.post(
            f"{BASE}/chat/completions",
            headers={"Authorization": f"Bearer {KUNCI}"},
            json={"model": MODEL, "messages": [
                {"role": "system", "content": sistem},
                {"role": "user", "content": isi}]},
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


@app.post("/ringkas", response_model=Ringkasan)
async def ringkas(m: TeksIn):
    if MODE == "tiruan":
        return Ringkasan(
            poin=["Ini ringkasan contoh pertama.", "Ini ringkasan contoh kedua."],
            kategori="lainnya",
        )
    try:
        jawaban = await tanya_llm(SISTEM, m.teks)
    except httpx.HTTPError:
        raise HTTPException(503, "Layanan AI tidak tersedia, coba lagi nanti")
    try:
        return Ringkasan.model_validate_json(jawaban)
    except ValidationError:
        raise HTTPException(502, "Jawaban AI tidak sesuai format")