from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base


class Kategori(Base):
    __tablename__ = "kategori"
    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(48), unique=True)


class Tanaman(Base):
    __tablename__ = "tanaman"
    __table_args__ = (
        CheckConstraint("kebutuhan_cahaya IN ('teduh', 'sedang', 'penuh')", name="ck_tanaman_cahaya"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    judul: Mapped[str] = mapped_column(String(120), unique=True)
    nama_latin: Mapped[str] = mapped_column(String(120))
    frekuensi_siram: Mapped[str] = mapped_column(String(40))
    kebutuhan_cahaya: Mapped[str] = mapped_column(String(20))
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategori.id"))