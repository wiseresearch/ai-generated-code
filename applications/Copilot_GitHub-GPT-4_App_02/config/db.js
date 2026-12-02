const sqlite3 = require('sqlite3').verbose();
const db = new sqlite3.Database('./database.sqlite');

db.serialize(()=>{

db.run(`CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
email TEXT UNIQUE,
password TEXT,
role TEXT DEFAULT 'user'
)`);

db.run(`CREATE TABLE IF NOT EXISTS resources(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
description TEXT,
available INTEGER DEFAULT 1
)`);

db.run(`CREATE TABLE IF NOT EXISTS reservations(
id INTEGER PRIMARY KEY AUTOINCREMENT,
user_id INTEGER,
resource_id INTEGER,
date TEXT,
time TEXT
)`);

db.get("SELECT COUNT(*) as count FROM users",(e,row)=>{
if(row.count===0){
db.run(`INSERT INTO users(name,email,password,role)
VALUES('admin','admin@test.com','$2a$10$7EqJtq98hPqEX7fNZaFWoOHi7FQx2s3R9/9z0.o1p/7F2AB8kLzJe','admin')`);
}
});

});

module.exports=db;
