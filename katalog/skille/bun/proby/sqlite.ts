import { Database } from "bun:sqlite";
const db = new Database(":memory:");
db.run("CREATE TABLE t (id INTEGER, nazwa TEXT)");
db.run("INSERT INTO t VALUES (1, 'Ala')");
const wiersz = db.query("SELECT * FROM t WHERE id = ?").get(1);
console.log(wiersz);
