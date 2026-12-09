import os
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, ValidationError

load_dotenv()
MODE = os.environ.get("LLM_MODE", "tiruan")
BASE = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("LLM_MODEL", "llama3.2")
KUNCI = os.environ.get("LLM_API_KEY", "")

router = APIRouter()


class SaranIn(BaseModel):
    nama: str = Field(min_length=2, max_length=100)
    nama_latin: str = Field(default="", max_length=100)


class Saran(BaseModel):
    kategori: Literal["Daun", "Bunga", "Sukulen", "Gantung"]
    alasan: str = Field(max_length=300)


SISTEM_SARAN = """Kamu membantu mengategorikan tanaman hias.
Balas HANYA JSON: {"kategori": salah satu dari Daun, Bunga, Sukulen, Gantung, "alasan": satu kalimat singkat}. Jangan menambah fakta."""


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


@router.post("/saran-kategori", response_model=Saran)
async def saran_kategori(m: SaranIn):
    if MODE == "tiruan":
        return Saran(kategori="Daun", alasan="Contoh jawaban mode tiruan.")
    try:
        jawaban = await tanya_llm(SISTEM_SARAN, f"{m.nama} ({m.nama_latin})")
    except httpx.HTTPError:
        raise HTTPException(503, "Layanan AI tidak tersedia, coba lagi nanti")
    try:
        return Saran.model_validate_json(jawaban)
    except ValidationError:
        raise HTTPException(502, "Jawaban AI tidak sesuai format")
