
INSERT INTO mahasiswa (nim, nama) VALUES ('124140018', 'Sena Permatasari');

INSERT INTO krs (mahasiswa_id, matkul_id, semester)
VALUES (4, 1, 3), (4, 3, 3), (4, 4, 3);

SELECT mhs.nim, mhs.nama AS mahasiswa, mk.kode, mk.nama AS matkul, mk.sks
FROM krs
JOIN mahasiswa mhs ON mhs.id = krs.mahasiswa_id
JOIN matkul mk ON mk.id = krs.matkul_id
WHERE krs.semester = 3
ORDER BY mhs.nim, mk.kode;