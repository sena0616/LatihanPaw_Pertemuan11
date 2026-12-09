import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import useKoleksi from '../hooks/useKoleksi.js'
import SaranKategori from '../components/SaranKategori.jsx'
import './Tambah.css'

const KATEGORI = ['Daun', 'Bunga', 'Sukulen', 'Gantung']
const CAHAYA = ['teduh', 'sedang', 'penuh']

const AWAL = {
  judul: '',
  kategori: KATEGORI[0],
  namaLatin: '',
  frekuensiSiram: '',
  kebutuhanCahaya: CAHAYA[0],
}

export default function Tambah() {
  const { tambah } = useKoleksi()
  const navigate = useNavigate()
  const [form, setForm] = useState(AWAL)
  const [galat, setGalat] = useState('')

  const ubah = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const simpan = async (e) => {
    e.preventDefault()

    const judul = form.judul.trim()
    const namaLatin = form.namaLatin.trim()
    const frekuensiSiram = form.frekuensiSiram.trim()

    if (judul.length < 3) {
      setGalat('Judul wajib diisi, minimal 3 karakter.')
      return
    }
    if (!namaLatin || !frekuensiSiram) {
      setGalat('Nama latin dan frekuensi siram wajib diisi.')
      return
    }

    try {
      await tambah({ ...form, judul, namaLatin, frekuensiSiram })
      navigate('/koleksi')
    } catch (err) {
      setGalat(err.message)
    }
  }

  return (
    <form id="form-tambah" className="formulir" onSubmit={simpan} noValidate>
      <h1>Tambah Tanaman</h1>

      <label htmlFor="judul">Judul</label>
      <input id="judul" name="judul" value={form.judul} onChange={ubah} />
      {galat && <p role="alert">{galat}</p>}

      <SaranKategori nama={form.judul} namaLatin={form.namaLatin} onPilih={(kat) => setForm((prev) => ({ ...prev, kategori: kat }))} />

      <label htmlFor="kategori">Kategori</label>
      <select id="kategori" name="kategori" value={form.kategori} onChange={ubah}>
        {KATEGORI.map((k) => (
          <option key={k}>{k}</option>
        ))}
      </select>

      <label htmlFor="namaLatin">Nama Latin</label>
      <input id="namaLatin" name="namaLatin" value={form.namaLatin} onChange={ubah} />

      <label htmlFor="frekuensiSiram">frekuensi Siram</label>
      <input id="frekuensiSiram" name="frekuensiSiram" value={form.frekuensiSiram} onChange={ubah} />

      <label htmlFor="kebutuhanCahaya">kebutuhan Cahaya</label>
      <select
        id="kebutuhanCahaya"
        name="kebutuhanCahaya"
        value={form.kebutuhanCahaya}
        onChange={ubah}
      >
        {CAHAYA.map((c) => (
          <option key={c}>{c}</option>
        ))}
      </select>

      <button type="submit">Simpan</button>
    </form>
  )
}