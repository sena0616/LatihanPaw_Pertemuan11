import { useRef, useState } from 'react'

const API = 'http://localhost:8000'

export default function SaranKategori({ nama, namaLatin, onPilih }) {
  const [memuat, setMemuat] = useState(false)
  const [galat, setGalat] = useState('')
  const [dariAI, setDariAI] = useState(false)
  const [alasan, setAlasan] = useState('')
  const kendali = useRef(null)

  async function saran() {
    kendali.current = new AbortController()
    setMemuat(true)
    setGalat('')
    try {
      const r = await fetch(`${API}/saran-kategori`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nama, nama_latin: namaLatin || '' }),
        signal: kendali.current.signal,
      })
      if (!r.ok) throw new Error(r.status)
      const data = await r.json()
      onPilih(data.kategori)
      setAlasan(data.alasan)
      setDariAI(true)
    } catch (e) {
      if (e.name !== 'AbortError') {
        setGalat('Gagal menyarankan kategori. Coba lagi atau pilih sendiri.')
      }
    } finally {
      setMemuat(false)
    }
  }

  return (
    <div style={{ margin: '0.5rem 0' }}>
      <button type="button" onClick={saran} disabled={memuat || nama.trim().length < 2}>
        Saran kategori
      </button>

      {memuat && (
        <div>
          <p role="status">Menyarankan kategori, biasanya 5 sampai 15 detik</p>
          <button type="button" onClick={() => kendali.current?.abort()}>
            Batalkan
          </button>
        </div>
      )}

      {dariAI && !memuat && (
        <p>
          <em>Dibuat AI, periksa sebelum dipakai.</em> {alasan}
        </p>
      )}

      {galat && <p role="alert">{galat}</p>}
    </div>
  )
}
