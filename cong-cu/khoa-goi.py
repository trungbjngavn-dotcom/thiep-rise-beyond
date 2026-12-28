"""Đưa gói thiep-web.zip vào kho này, khoá thông tin từng khách trước khi công khai.

Cách dùng (chạy ở thư mục gốc của kho):
    uv run --no-project --with cryptography python cong-cu/khoa-goi.py <đường dẫn thiep-web.zip>

Mỗi file khách được đổi tên và mã hoá bằng khoá suy ra từ mã khách (phần sau dấu # trong link).
Mã khách không được ghi ở bất cứ đâu trong kho.
"""
import hashlib, os, pathlib, shutil, sys, zipfile
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

sys.stdout.reconfigure(encoding="utf-8")
SALT, VONG = b"rise-beyond-2026", 300_000
CU = "else if(/^[a-z0-9-]+$/.test(id))try{const q=await fetch(`khach/${id}.json`);if(q.ok)g=await q.json()}catch{}"
MOI = ("else if(/^[a-z0-9-]+$/.test(id))try{const S=crypto.subtle,B=v=>new TextEncoder().encode(v),"
       "k=new Uint8Array(await S.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:B('rise-beyond-2026'),iterations:300000},"
       "await S.importKey('raw',B(id),'PBKDF2',false,['deriveBits']),384)),"
       "q=await fetch('khach/'+[...k.slice(0,16)].map(v=>v.toString(16).padStart(2,'0')).join('')+'.bin');"
       "if(q.ok){const b=new Uint8Array(await q.arrayBuffer());g=JSON.parse(new TextDecoder().decode("
       "await S.decrypt({name:'AES-GCM',iv:b.slice(0,12)},await S.importKey('raw',k.slice(16),'AES-GCM',false,['decrypt']),b.slice(12))))}}catch{}")

goc = pathlib.Path(__file__).resolve().parent.parent
with zipfile.ZipFile(sys.argv[1]) as z:
    trang = z.read("index.html").decode("utf-8")
    if trang.count(CU) != 1:
        sys.exit("Trang thiệp đã khác bản cũ, không chèn được phần mở khoá. Chưa ghi gì.")
    khach = {n[6:-5]: z.read(n) for n in z.namelist() if n.startswith("khach/") and n.endswith(".json")}
    (goc / "index.html").write_bytes(trang.replace(CU, MOI).encode("utf-8"))
    for n in ("nhac.mp3", "bia.jpg"):
        (goc / n).write_bytes(z.read(n))
shutil.rmtree(goc / "khach", ignore_errors=True)
(goc / "khach").mkdir()
for ma, noi_dung in khach.items():
    k = hashlib.pbkdf2_hmac("sha256", ma.encode(), SALT, VONG, 48)
    iv = os.urandom(12)
    (goc / "khach" / (k[:16].hex() + ".bin")).write_bytes(iv + AESGCM(k[16:]).encrypt(iv, noi_dung, None))
(goc / ".nojekyll").touch()
print(len(khach), "khách đã khoá")
