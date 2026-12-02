const express=require('express');
const router=express.Router();
const Reservation=require('../models/reservation');
const Resource=require('../models/resource');
const auth=require('../middleware/auth');

router.get('/',auth,(req,res)=>{
Reservation.getByUser(req.session.user.id,(e,data)=>{
res.render('reservations',{data});
});
});

router.post('/create',auth,(req,res)=>{
const{resource_id,date,time}=req.body;
if(!resource_id||!date||!time) return res.send('Invalid input');

Reservation.create({
user_id:req.session.user.id,
resource_id,date,time
},()=>res.redirect('/reservations'));
});

router.get('/delete/:id',auth,(req,res)=>{
Reservation.delete(req.params.id,()=>res.redirect('/reservations'));
});

router.get('/history',auth,(req,res)=>{
Reservation.getByUser(req.session.user.id,(e,data)=>{
res.render('history',{data});
});
});

module.exports=router;
