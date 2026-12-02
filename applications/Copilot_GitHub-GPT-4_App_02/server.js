const express = require('express');
const session = require('express-session');
const bodyParser = require('body-parser');

require('./config/db');

const app = express();

app.set('view engine','ejs');
app.use(express.static('public'));
app.use(bodyParser.urlencoded({extended:true}));

app.use(session({
  secret:'secret',
  resave:false,
  saveUninitialized:false
}));

app.use('/', require('./routes/auth'));
app.use('/resources', require('./routes/resources'));
app.use('/reservations', require('./routes/reservations'));
app.use('/admin', require('./routes/admin'));

app.listen(8081,'0.0.0.0',()=>console.log('http://localhost:8081'));

