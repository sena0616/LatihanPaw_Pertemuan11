import { useEffect, useState } from 'react'
import { KoleksiContext } from './koleksiContext.js'

const API = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

function dariApi(t) {
  return {
    id: String(t.id),
    judul: t.judul,
    kategori: t.kategori,
    namaLatin: t.nama_latin,
    frekuensiSiram: t.frekuensi_siram,
    kebutuhanCahaya: t.kebutuhan_cahaya,
  }
}

function keApi(item) {
  return {
    judul: item.judul,
    kategori: item.kategori,
    nama_latin: item.namaLatin,
    frekuensi_siram: item.frekuensiSiram,
    kebutuhan_cahaya: item.kebutuhanCahaya,
  }
}

async function pesanError(res) {
  try {
    const data = await res.json()
    if (typeof data.detail === 'string') return data.detail
    return 'Data tidak valid, periksa isian form'
  } catch {
    return `Permintaan gagal (status ${res.status})`
  }
}

export function KoleksiProvider({ children }) {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    async function muat() {
      try {
        const res = await fetch(`${API}/tanaman`)
        if (!res.ok) throw new Error(`Gagal memuat data (status ${res.status})`)
        const data = await res.json()
        setItems(data.map(dariApi))
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }
    muat()
  }, [])

  const tambah = async (item) => {
    const res = await fetch(`${API}/tanaman`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(keApi(item)),
    })
    if (!res.ok) throw new Error(await pesanError(res))
    const baru = dariApi(await res.json())
    setItems((lama) => [...lama, baru])
    return baru
  }

  const hapus = async (id) => {
    const res = await fetch(`${API}/tanaman/${id}`, { method: 'DELETE' })
    if (!res.ok) throw new Error(await pesanError(res))
    setItems((lama) => lama.filter((item) => item.id !== id))
  }

  return (
    <KoleksiContext.Provider value={{ items, loading, error, tambah, hapus }}>
      {children}
    </KoleksiContext.Provider>
  )
}