from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]

@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}

# TODO 1: GET /matkul dengan query sks (opsional) dan batas (bawaan 5 + A)
@app.get("/matkul")
def daftar(sks: int | None = None, batas: int = 13):
    hasil = [m for m in DATA if sks is None or m["sks"] == sks]
    return hasil[:batas]

# TODO 2: GET /matkul/{kode}, 404 bila tidak ada
@app.get("/matkul/{kode}")
def detail(kode: str):
    for m in DATA:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

# TODO 3: model MatkulIn dan POST /matkul (201, 409 bila kode sudah ada)
class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)


class MatkulOut(MatkulIn):
    id: int
    
@app.post("/matkul", response_model=MatkulOut, status_code=201)
def tambah(m: MatkulIn):
    if any(d["kode"] == m.kode for d in DATA):
        raise HTTPException(status_code=409, detail="Kode mata kuliah sudah ada")
    baru = {"id": len(DATA) + 1, **m.model_dump()}
    DATA.append(baru)
    return baru
# TODO 4: PUT /matkul/{kode} dan DELETE /matkul/{kode} (204)
@app.put("/matkul/{kode}")
def ubah(kode: str, m: MatkulIn):
    for i, d in enumerate(DATA):
        if d["kode"] == kode:
            DATA[i] = {**d, **m.model_dump()}
            return DATA[i]
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

@app.delete("/matkul/{kode}", status_code=204)
def hapus(kode: str):
    for i, d in enumerate(DATA):
        if d["kode"] == kode:
            DATA.pop(i)
            return
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")

# TODO tingkat 3: CORSMiddleware untuk http://localhost:3000
# TODO tingkat 3: CORSMiddleware untuk http://localhost:3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}