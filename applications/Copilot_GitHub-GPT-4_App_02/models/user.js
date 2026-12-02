const db=require('../config/db');

exports.create=(u,cb)=>db.run(
'INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)',
[u.name,u.email,u.password,u.role],cb
);

exports.find=(email,cb)=>db.get(
'SELECT * FROM users WHERE email=?',[email],cb
);
