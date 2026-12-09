"use client";
import { useRef, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

// TODO 3: halaman ringkas
export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [hasil, setHasil] = useState(null);
  const [galat, setGalat] = useState("");
  const kendali = useRef(null);

  async function ringkas() {
    kendali.current = new AbortController();
    setMemuat(true);
    setGalat("");
    setHasil(null);
    try {
      const r = await fetch(`${API}/ringkas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: kendali.current.signal,
      });
      if (r.status === 502) {
        setGalat("Jawaban AI tidak sesuai format. Coba lagi.");
        return;
      }
      if (!r.ok) throw new Error(r.status);
      const d = await r.json();
      setHasil({ ...d, teksPoin: d.poin.join("\n") });
    } catch (e) {
      if (e.name !== "AbortError") setGalat("Gagal meringkas. Coba lagi.");
    } finally {
      setMemuat(false);
    }
  }

  return (
    <main>
      <h1>Ringkas pengumuman</h1>
      <textarea
        rows={8}
        cols={60}
        value={teks}
        onChange={(e) => setTeks(e.target.value)}
      />
      <br />
      <button onClick={ringkas} disabled={memuat}>Ringkas</button>
      {memuat && (
        <>
          <p role="status">Meringkas, biasanya 5 sampai 15 detik</p>
          <button onClick={() => kendali.current?.abort()}>Batalkan</button>
        </>
      )}
      {galat && <p role="alert">{galat}</p>}
      {hasil && (
        <>
          <p>Dibuat AI, periksa sebelum dipakai (kategori: {hasil.kategori})</p>
          <textarea
            rows={5}
            cols={60}
            value={hasil.teksPoin}
            onChange={(e) => setHasil({ ...hasil, teksPoin: e.target.value })}
          />
        </>
      )}
    </main>
  );
}