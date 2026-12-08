// TODO 1.1: komponen KartuMatkul({ kode, nama, sks }) berupa <article> bergaya kartu.module.css
import styles from "./kartu.module.css";

export default function KartuMatkul({ kode, nama, sks }) {
  return (
    <article className={styles.kartu}>
      <strong>{kode}</strong>
      <div>{nama}</div>
      <div>{sks} SKS</div>
    </article>
  );
}