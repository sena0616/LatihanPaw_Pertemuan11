from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import get_db
from .models import Kategori, Tanaman
from .saran import router as saran_router

app = FastAPI(title="API PLANTOPIA")

# supaya website React (Vite) boleh memanggil API ini
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(saran_router)

DB = Annotated[Session, Depends(get_db)]


class TanamanIn(BaseModel):
    judul: str = Field(min_length=1, max_length=120)
    nama_latin: str = Field(min_length=1, max_length=120)
    frekuensi_siram: str = Field(min_length=1, max_length=40)
    kebutuhan_cahaya: Literal["teduh", "sedang", "penuh"]
    kategori: str = Field(min_length=1, max_length=48)


class TanamanOut(TanamanIn):
    id: int


def ke_out(t: Tanaman, nama_kategori: str) -> TanamanOut:
    return TanamanOut(
        id=t.id,
        judul=t.judul,
        nama_latin=t.nama_latin,
        frekuensi_siram=t.frekuensi_siram,
        kebutuhan_cahaya=t.kebutuhan_cahaya,
        kategori=nama_kategori,
    )


def id_kategori(db: Session, nama: str) -> int:
    kid = db.scalar(select(Kategori.id).where(Kategori.nama == nama))
    if kid is None:
        raise HTTPException(422, f"Kategori '{nama}' tidak ada")
    return kid


def ambil_baris(db: Session, tanaman_id: int):
    baris = db.execute(
        select(Tanaman, Kategori.nama)
        .join(Kategori, Tanaman.kategori_id == Kategori.id)
        .where(Tanaman.id == tanaman_id)
    ).first()
    if baris is None:
        raise HTTPException(404, "Tanaman tidak ditemukan")
    return baris


@app.get("/kategori")
def daftar_kategori(db: DB):
    return db.scalars(select(Kategori.nama).order_by(Kategori.id)).all()


@app.get("/tanaman", response_model=list[TanamanOut])
def daftar_tanaman(db: DB, kategori: str | None = None):
    q = select(Tanaman, Kategori.nama).join(Kategori, Tanaman.kategori_id == Kategori.id)
    if kategori:
        q = q.where(Kategori.nama == kategori)
    return [ke_out(t, nama) for t, nama in db.execute(q.order_by(Tanaman.id)).all()]


@app.get("/tanaman/{tanaman_id}", response_model=TanamanOut)
def detail_tanaman(tanaman_id: int, db: DB):
    t, nama = ambil_baris(db, tanaman_id)
    return ke_out(t, nama)


@app.post("/tanaman", response_model=TanamanOut, status_code=201)
def tambah_tanaman(data: TanamanIn, db: DB):
    t = Tanaman(
        judul=data.judul,
        nama_latin=data.nama_latin,
        frekuensi_siram=data.frekuensi_siram,
        kebutuhan_cahaya=data.kebutuhan_cahaya,
        kategori_id=id_kategori(db, data.kategori),
    )
    db.add(t)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Judul tanaman sudah ada")
    db.refresh(t)
    return ke_out(t, data.kategori)


@app.put("/tanaman/{tanaman_id}", response_model=TanamanOut)
def ubah_tanaman(tanaman_id: int, data: TanamanIn, db: DB):
    t, _ = ambil_baris(db, tanaman_id)
    t.judul = data.judul
    t.nama_latin = data.nama_latin
    t.frekuensi_siram = data.frekuensi_siram
    t.kebutuhan_cahaya = data.kebutuhan_cahaya
    t.kategori_id = id_kategori(db, data.kategori)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Judul tanaman sudah ada")
    return ke_out(t, data.kategori)


@app.delete("/tanaman/{tanaman_id}", status_code=204)
def hapus_tanaman(tanaman_id: int, db: DB):
    t, _ = ambil_baris(db, tanaman_id)
    db.delete(t)
    db.commit()
    return Response(status_code=204)