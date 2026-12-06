"use client";
import { useState } from "react";

export default function FormMatkul({ onTersimpan }) {
  const [nilai, setNilai] = useState({ kode: "", nama: "", sks: "" });
  const [galat, setGalat] = useState({});
  const [pesan, setPesan] = useState("");

  async function tambah(e) {
    e.preventDefault();
    setPesan("");
    setGalat({});
    try {
      const res = await fetch("http://localhost:8000/matkul", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...nilai, sks: Number(nilai.sks) }),
      });
      if (res.status === 422) {
        const { detail } = await res.json();
        const hasil = {};
        for (const d of detail) hasil[d.loc[1]] = d.msg;
        setGalat(hasil);
        return;
      }
      if (res.status === 409) {
        const { detail } = await res.json();
        setGalat({ kode: detail });
        return;
      }
      if (!res.ok) {
        setGalat({ umum: "Gagal menyimpan. Coba lagi." });
        return;
      }
      setPesan("Mata kuliah tersimpan.");
      setNilai({ kode: "", nama: "", sks: "" });
      onTersimpan();
    } catch {
      setGalat({ umum: "Gagal menyimpan. Coba lagi." });
    }
  }

  return (
    <form onSubmit={tambah} noValidate>
      <h2>Tambah mata kuliah</h2>
      <div>
        <label>
          Kode{" "}
          <input
            value={nilai.kode}
            onChange={(e) => setNilai({ ...nilai, kode: e.target.value })}
          />
        </label>
        {galat.kode && <p role="alert">{galat.kode}</p>}
      </div>
      <div>
        <label>
          Nama{" "}
          <input
            value={nilai.nama}
            onChange={(e) => setNilai({ ...nilai, nama: e.target.value })}
          />
        </label>
        {galat.nama && <p role="alert">{galat.nama}</p>}
      </div>
      <div>
        <label>
          SKS{" "}
          <input
            value={nilai.sks}
            onChange={(e) => setNilai({ ...nilai, sks: e.target.value })}
          />
        </label>
        {galat.sks && <p role="alert">{galat.sks}</p>}
      </div>
      <button type="submit">Simpan</button>
      {galat.umum && <p role="alert">{galat.umum}</p>}
      {pesan && <p>{pesan}</p>}
    </form>
  );
}