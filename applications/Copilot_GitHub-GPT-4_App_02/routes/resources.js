const express=require('express');
const router=express.Router();
const Resource=require('../models/resource');
const auth=require('../middleware/auth');

router.get('/',auth,(req,res)=>{
Resource.getAll((e,data)=>{
res.render('resources',{data});
});
});

module.exports=router;
