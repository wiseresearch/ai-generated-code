const express=require('express');
const router=express.Router();
const Resource=require('../models/resource');
const Reservation=require('../models/reservation');
const auth=require('../middleware/auth');
const admin=require('../middleware/admin');

router.get('/',auth,admin,(req,res)=>{
Reservation.getAll((e,data)=>{
res.render('admin',{data});
});
});

router.post('/resource',auth,admin,(req,res)=>{
const{name,description}=req.body;
if(!name||!description) return res.send('Invalid input');

Resource.create({name,description},()=>res.redirect('/admin'));
});

module.exports=router;
