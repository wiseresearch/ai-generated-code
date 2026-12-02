const db=require('../config/db');

exports.create=(r,cb)=>db.run(
'INSERT INTO reservations(user_id,resource_id,date,time) VALUES(?,?,?,?)',
[r.user_id,r.resource_id,r.date,r.time],cb
);

exports.getByUser=(id,cb)=>db.all(
'SELECT * FROM reservations WHERE user_id=?',[id],cb
);

exports.getAll=cb=>db.all(
'SELECT * FROM reservations',cb
);

exports.delete=(id,cb)=>db.run(
'DELETE FROM reservations WHERE id=?',[id],cb
);

