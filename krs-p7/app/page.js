// TODO 1.2: tampilkan 3 + (A mod 3) KartuMatkul dengan map dan key
// TODO 2: tombol Ambil mata kuliah, total SKS di atas, batas 20 + B SKS (butuh "use client")
// TODO 3: ganti array tetap dengan data dari /matkul.json (useEffect, teks memuat, pesan gagal)
"use client";
import { useEffect, useState } from "react";
import KartuMatkul from "../components/KartuMatkul";
import FormMatkul from "../components/FormMatkul";

export default function Beranda() {
  const [data, setData] = useState(null);
  const [galat, setGalat] = useState(null);

  function muat() {
    fetch("http://localhost:8000/matkul")
      .then((r) => {
        if (!r.ok) throw new Error("Server membalas " + r.status);
        return r.json();
      })
      .then(setData)
      .catch(setGalat);
  }

  useEffect(() => {
    muat();
  }, []);

  return (
    <main>
      <h1>Mata kuliah</h1>
      <FormMatkul onTersimpan={muat} />
      {galat && <p role="alert">Gagal memuat: {galat.message}</p>}
      {!galat && !data && <p>Memuat...</p>}
      {data &&
        data.map((m) => (
          <KartuMatkul key={m.kode} kode={m.kode} nama={m.nama} sks={m.sks} />
        ))}
    </main>
  );
}