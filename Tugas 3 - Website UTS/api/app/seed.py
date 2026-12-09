import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import engine
from .models import Kategori, Tanaman

# koleksi.json ada di folder web (proyek React)
SUMBER = Path(__file__).resolve().parents[2] / "web" / "public" / "data" / "koleksi.json"


def main():
    data = json.loads(SUMBER.read_text(encoding="utf-8"))
    with Session(engine) as db:
        # 1. kategori: tambah yang belum ada
        peta = {k.nama: k.id for k in db.scalars(select(Kategori))}
        for nama in dict.fromkeys(d["kategori"] for d in data):
            if nama not in peta:
                k = Kategori(nama=nama)
                db.add(k)
                db.flush()
                peta[nama] = k.id

        # 2. tanaman: lewati yang judulnya sudah ada
        ada = set(db.scalars(select(Tanaman.judul)))
        baru = 0
        for d in data:
            if d["judul"] in ada:
                continue
            db.add(Tanaman(
                judul=d["judul"],
                nama_latin=d["namaLatin"],
                frekuensi_siram=d["frekuensiSiram"],
                kebutuhan_cahaya=d["kebutuhanCahaya"],
                kategori_id=peta[d["kategori"]],
            ))
            baru += 1
        db.commit()
        print(f"Selesai: {baru} tanaman baru ditambahkan.")


if __name__ == "__main__":
    main()