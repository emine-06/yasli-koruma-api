from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel
import sqlite3
import json

app = FastAPI()

class NumaraSorgu(BaseModel):
    telefon_numarasi: str

def veritabani_hazirla():
    baglanti = sqlite3.connect("veritabani.db")
    cursor = baglanti.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kara_liste (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telefon TEXT UNIQUE,
            neden TEXT
        )
    """)
    ornek_numaralar = [
        ("05551112233", "Raporlanmis dolandirici numara."),
        ("05329998877", "Sahte banka personeli aramasi.")
    ]
    for numara, neden in ornek_numaralar:
        try:
            cursor.execute("INSERT INTO kara_liste (telefon, neden) VALUES (?, ?)", (numara, neden))
        except sqlite3.IntegrityError:
            pass
    baglanti.commit()
    baglanti.close()

veritabani_hazirla()

# ==========================================
# 1. EKRAN: YAŞLILARIN GÖRECEĞİ MOBİL YÜZ (HATA VERMEYEN GÜVENLİ METİN)
# ==========================================
@app.get("/", response_class=HTMLResponse)
def ana_sayfa():
    baglanti = sqlite3.connect("veritabani.db")
    cursor = baglanti.cursor()
    cursor.execute("SELECT telefon FROM kara_liste")
    db_numaralari = [satir[0] for satir in cursor.fetchall()]
    baglanti.close()
    
    kara_liste_json = json.dumps(db_numaralari)

    # f-string kullanmıyoruz, böylece süslü parantez hataları kökten çözülüyor!
    mobil_html = """
    <!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Süper Kalkan Mobil</title>
        <style>
            body { font-family: sans-serif; background-color: #f0f4f8; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
            .telefon-ekrani { background: white; padding: 30px; border-radius: 30px; box-shadow: 0 15px 35px rgba(0,0,0,0.15); text-align: center; max-width: 380px; width: 85%; border: 4px solid #2c3e50; }
            .logo-alani { background-color: #2ecc71; width: 100px; height: 100px; border-radius: 50%; display: flex; justify-content: center; align-items: center; margin: 0 auto 15px auto; box-shadow: 0 5px 15px rgba(46, 204, 113, 0.4); }
            h1 { color: #2c3e50; font-size: 24px; margin-bottom: 5px; font-weight: bold; }
            .alt-baslik { color: #7f8c8d; font-size: 14px; margin-top: 0; margin-bottom: 25px; }
            .ayar-kutusu { background-color: #ebf5fb; padding: 18px; border-radius: 15px; margin: 20px 0; display: flex; justify-content: space-between; align-items: center; box-shadow: inset 0 2px 5px rgba(0,0,0,0.02); }
            .ayar-metni { text-align: left; padding-right: 10px; }
            .ayar-baslik { font-weight: bold; color: #2980b9; font-size: 16px; }
            .ayar-detay { font-size: 12px; color: #566573; margin-top: 4px; }
            .test-alani { margin-top: 25px; padding-top: 20px; border-top: 2px dashed #bdc3c7; }
            .test-baslik { font-weight: bold; color: #2c3e50; margin-bottom: 12px; font-size: 15px; }
            input[type="text"] { width: 85%; padding: 14px; font-size: 18px; border: 2px solid #bdc3c7; border-radius: 12px; margin-bottom: 12px; text-align: center; color: #2c3e50; }
            button { background-color: #3498db; color: white; border: none; padding: 14px; font-size: 16px; font-weight: bold; border-radius: 12px; cursor: pointer; width: 95%; transition: 0.2s; }
            button:active { transform: scale(0.98); }
            #sonuc { margin-top: 15px; padding: 15px; border-radius: 12px; font-weight: bold; font-size: 16px; display: none; line-height: 1.4; }
            .footer { font-size: 11px; color: #bdc3c7; margin-top: 30px; border-top: 1px solid #eceff1; padding-top: 15px; }
        </style>
    </head>
    <body>

        <div class="telefon-ekrani">
            <div class="logo-alani">
                <span style="font-size: 45px;">🛡️</span>
            </div>
            <h1>SÜPER KALKAN</h1>
            <p class="alt-baslik">Gelişmiş Yaşlı Koruma Sistemi</p>
            
            <div class="ayar-kutusu">
                <div class="ayar-metni">
                    <div class="ayar-baslik">🔒 Sadece Tanıdıklar Arasın</div>
                    <div class="ayar-detay">Rehberinizde kayıtlı olmayan numaralar telefonu çaldıramaz.</div>
                </div>
                <input type="checkbox" id="yalnizcaRehber" checked style="transform: scale(1.6); cursor: pointer;">
            </div>
            
            <div class="test-alani">
                <p class="test-baslik">🚨 Telefon Çalıyor Simülatörü</p>
                <input type="text" id="numaraInput" placeholder="Arayan Numarayı Yazın">
                <button onclick="numaraKontrolEt()">Aramayı İncele</button>
                <div id="sonuc"></div>
            </div>
            
            <div class="footer">
                Kırşehir Ahi Evran Üni. Projesi © 2026
            </div>
        </div>

        <script>
            var yasliRehberi = ["05321112233", "05445556677"];
            
            // Python'dan gelen JSON verisini buraya enjekte ediyoruz
            var merkezKaraListe = DATA_FROM_PYTHON;

            function numaraKontrolEt() {
                var numara = document.getElementById("numaraInput").value.trim().replace(/\s+/g, '');
                var rehberAyariAcikMi = document.getElementById("yalnizcaRehber").checked;
                var sonucDiv = document.getElementById("sonuc");
                
                if(numara == "") { alert("Lütfen bir numara yazın!"); return; }
                sonucDiv.style.display = "block";
                
                if (yasliRehberi.includes(numara)) {
                    sonucDiv.style.backgroundColor = "#2ecc71"; sonucDiv.style.color = "white";
                    sonucDiv.innerHTML = "✅ TANIDIK ARAYAN<br><span style='font-size:12px; font-weight:normal;'>Rehberde kayıtlı evlat/torun.</span>";
                    return;
                }
                
                if (rehberAyariAcikMi) {
                    sonucDiv.style.backgroundColor = "#e74c3c"; sonucDiv.style.color = "white";
                    sonucDiv.innerHTML = "❌ BİLİNMEYEN NUMARA ENGELLENDİ<br><span style='font-size:12px; font-weight:normal;'>'Sadece rehber' ayarı açık olduğu için bilinmeyen numara reddedildi.</span>";
                    return;
                }
                
                if (merkezKaraListe.includes(numara)) {
                    sonucDiv.style.backgroundColor = "#e74c3c"; sonucDiv.style.color = "white";
                    sonucDiv.innerHTML = "❌ SQLITE: DOLANDIRICI YAKALANDI!<br><span style='font-size:12px; font-weight:normal;'>Bu numara merkez veritabanında sabıkalıdır!</span>";
                    return;
                }
                
                if (!numara.startsWith("+90") && !numara.startsWith("0")) {
                    sonucDiv.style.backgroundColor = "#e74c3c"; sonucDiv.style.color = "white";
                    sonucDiv.innerHTML = "❌ YABANCI ÜLKE KODU!<br><span style='font-size:12px; font-weight:normal;'>Yurt dışı araması otomatik engellendi.</span>";
                    return;
                }
                
                sonucDiv.style.backgroundColor = "#f1c40f"; sonucDiv.style.color = "#2c3e50";
                sonucDiv.innerHTML = "⚠️ BİLİNMEYEN TÜRK NUMARASI<br><span style='font-size:12px; font-weight:normal;'>Rehberde yok, şikayet de yok. Akrabanız olabilir, dikkatli konuşun.</span>";
            }
        </script>
    </body>
    </html>
    """.replace("DATA_FROM_PYTHON", kara_liste_json) # Güvenli değiştirme yöntemi
    
    return mobil_html


# ==========================================
# 2. EKRAN: GİZLİ YÖNETİM PANELİ (`/mypanel`)
# ==========================================
@app.get("/mypanel", response_class=HTMLResponse)
def yonetim_paneli():
    baglanti = sqlite3.connect("veritabani.db")
    cursor = baglanti.cursor()
    cursor.execute("SELECT id, telefon, neden FROM kara_liste")
    numaralar = cursor.fetchall()
    baglanti.close()

    tablo_satirlari = ""
    for satir in numaralar:
        tablo_satirlari += f"""
        <tr>
            <td>{satir[0]}</td>
            <td><b>{satir[1]}</b></td>
            <td>{satir[2]}</td>
            <td><a href="/mypanel/sil/{satir[0]}" style="color:red; text-decoration:none; font-weight:bold;">❌ Sil</a></td>
        </tr>
        """

    panel_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Sistem Yönetim Paneli</title>
        <style>
            body {{ font-family: sans-serif; background-color: #2c3e50; color: white; padding: 20px; }}
            .panel-kutusu {{ background: #34495e; padding: 25px; border-radius: 15px; max-width: 700px; margin: auto; }}
            h2 {{ border-bottom: 2px solid #1abc9c; padding-bottom: 10px; color: #1abc9c; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; background: #2c3e50; }}
            th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #4f5d73; }}
            th {{ background-color: #1abc9c; color: white; }}
            .form-kutusu {{ background: #2c3e50; padding: 15px; border-radius: 10px; margin-bottom: 20px; }}
            input, button {{ padding: 10px; margin: 5px 0; border-radius: 5px; border: none; font-size: 15px; }}
            input {{ width: 90%; }}
            button {{ background: #1abc9c; color: white; cursor: pointer; font-weight: bold; width: 94%; }}
        </style>
    </head>
    <body>
        <div class="panel-kutusu">
            <h2>⚙️ Merkez Veritabanı Yönetim Paneli</h2>
            <p>Şu an SQLite veritabanındaki aktif dolandırıcı listesini görüyorsun.</p>
            <div class="form-kutusu">
                <h3>➕ Yeni Dolandırıcı Numara Ekle</h3>
                <form action="/mypanel/ekle" method="post">
                    <input type="text" name="telefon" placeholder="Telefon Numarası (Örn: 05559998877)" required><br>
                    <input type="text" name="neden" placeholder="Engelleme Nedeni (Örn: Şüpheli Kargo)" required><br>
                    <button type="submit">Veritabanına Kaydet</button>
                </form>
            </div>
            <h3>📋 Kara Listedeki Numaralar</h3>
            <table>
                <tr>
                    <th>ID</th>
                    <th>Telefon Numarası</th>
                    <th>Neden</th>
                    <th>İşlem</th>
                </tr>
                {tablo_satirlari}
            </table>
        </div>
    </body>
    </html>
    """
    return panel_html

@app.post("/mypanel/ekle")
def panelden_ekle(telefon: str = Form(...), neden: str = Form(...)):
    baglanti = sqlite3.connect("veritabani.db")
    cursor = baglanti.cursor()
    try:
        cursor.execute("INSERT INTO kara_liste (telefon, neden) VALUES (?, ?)", (telefon.strip().replace(" ", ""), neden))
        baglanti.commit()
    except sqlite3.IntegrityError:
        pass
    baglanti.close()
    return RedirectResponse(url="/mypanel", status_code=303)

@app.get("/mypanel/sil/{numara_id}")
def panelden_sil(numara_id: int):
    baglanti = sqlite3.connect("veritabani.db")
    cursor = baglanti.cursor()
    cursor.execute("DELETE FROM kara_liste WHERE id = ?", (numara_id,))
    baglanti.commit()
    baglanti.close()
    return RedirectResponse(url="/mypanel", status_code=303)

@app.post("/kontrol")
def numara_kontrol(veri: NumaraSorgu):
    numara = veri.telefon_numarasi.strip().replace(" ", "")
    baglanti = sqlite3.connect("veritabani.db")
    cursor = baglanti.cursor()
    cursor.execute("SELECT neden FROM kara_liste WHERE telefon = ?", (numara,))
    sonuc = cursor.fetchone()
    baglanti.close()
    
    if sonuc:
        return {"engelle": True, "neden": sonuc[0]}
    if numara.startswith("+90") or numara.startswith("0"):
        return {"engelle": False, "neden": "Bilinmeyen Turk numarasi."}
    return {"engelle": True, "neden": "Yabanci numara."}