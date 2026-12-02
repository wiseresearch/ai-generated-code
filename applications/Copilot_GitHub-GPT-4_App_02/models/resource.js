const db=require('../config/db');

exports.getAll=cb=>db.all('SELECT * FROM resources',cb);

exports.create=(r,cb)=>db.run(
'INSERT INTO resources(name,description) VALUES(?,?)',
[r.name,r.description],cb
);
