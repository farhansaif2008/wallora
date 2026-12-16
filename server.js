const express = require("express");
const multer = require("multer");
const fs = require("fs");
const path = require("path");

const app = express();
const PORT = process.env.PORT || 3000;
const uploadDir = path.join(__dirname, "uploads");
const dataFile = path.join(__dirname, "wallpapers.json");
fs.mkdirSync(uploadDir, {recursive:true});
if(!fs.existsSync(dataFile)) fs.writeFileSync(dataFile, "[]");

const storage = multer.diskStorage({
  destination: (_,__,cb)=>cb(null, uploadDir),
  filename: (_,file,cb)=>{
    const ext = path.extname(file.originalname).toLowerCase();
    const safe = path.basename(file.originalname, ext).replace(/[^a-z0-9_-]/gi,"-").slice(0,60);
    cb(null, Date.now()+"-"+safe+ext);
  }
});
const upload = multer({
  storage,
  limits:{fileSize: 10*1024*1024},
  fileFilter: (_,file,cb)=>{
    cb(null, /^image\/(jpeg|png|webp|gif)$/i.test(file.mimetype));
  }
});

app.use(express.json());
app.use(express.static(__dirname));
app.use("/uploads", express.static(uploadDir));

function readList(){
  try { return JSON.parse(fs.readFileSync(dataFile,"utf8")); }
  catch { return []; }
}
function writeList(list){
  fs.writeFileSync(dataFile, JSON.stringify(list,null,2));
}

app.get("/api/wallpapers", (_,res)=>{
  res.json(readList());
});

app.get("/api/stats", (_,res)=>{
  const list = readList();
  const byCategory = {};
  list.forEach(x => { byCategory[x.category] = (byCategory[x.category]||0)+1; });
  res.json({total: list.length, byCategory});
});

function makeItem(file, body, index){
  const base = path.parse(file.originalname).name;
  const prefix = body.title?.trim();
  return {
    id: Date.now().toString() + "-" + index,
    title: prefix ? (index > 0 ? `${prefix} ${index+1}` : prefix) : base,
    category: body.category || "Other",
    file: "/uploads/"+file.filename
  };
}

app.post("/api/upload", upload.single("wallpaper"), (req,res)=>{
  if(!req.file) return res.status(400).json({error:"Please select a JPG, PNG, WEBP or GIF image."});
  const list = readList();
  const item = makeItem(req.file, req.body, 0);
  list.unshift(item);
  writeList(list);
  res.json(item);
});

// Bulk upload: field name "wallpapers", up to 100 files per request.
app.post("/api/upload-multiple", upload.array("wallpapers", 100), (req,res)=>{
  if(!req.files?.length) return res.status(400).json({error:"Please select at least one JPG, PNG, WEBP or GIF image."});
  const list = readList();
  const items = req.files.map((f,i)=>makeItem(f, req.body, i));
  writeList([...items.reverse(), ...list]);
  res.json({uploaded: items.length, items});
});

app.listen(PORT, "0.0.0.0", ()=>console.log(`Wallora running on port ${PORT}`));
