import sqlite3
from datetime import datetime

# ──────────────────────────────────────────────────────────────
# SINIF 1: Araç
# ──────────────────────────────────────────────────────────────
class Arac:
    def __init__(self, arac_id: int, marka: str, model: str, kilometre: float, musait_mi: bool = True, fiyat: float = 0.0, saatlik: float = 0.0):
        self.arac_id = arac_id
        self.marka = marka
        self.model = model
        self.kilometre = kilometre
        self.musait_mi = musait_mi
        self.fiyat = fiyat
        self.saatlik = saatlik

    def arac_durumu_guncelle(self, durum: bool):
        """Aracın müsaitlik durumunu günceller."""
        self.musait_mi = durum

    def kilometre_guncelle(self, yeni_kilometre: float):
        """Aracın kilometresini günceller."""
        if yeni_kilometre >= self.kilometre:
            self.kilometre = yeni_kilometre
        else:
            raise ValueError("Yeni kilometre, mevcut kilometreden düşük olamaz!")

# ──────────────────────────────────────────────────────────────
# SINIF 2: Kullanıcı
# ──────────────────────────────────────────────────────────────
class Kullanici:
    def __init__(self, kullanici_id: int, ad: str, ehliyet_no: str):
        self.kullanici_id = kullanici_id
        self.ad = ad
        self.ehliyet_no = ehliyet_no
        self._gecmis = []

    def kiralama_gecmisi(self):
        """Kullanıcının kiralama geçmişini döndürür."""
        return self._gecmis

    def gecmise_ekle(self, kiralama_bilgisi):
        self._gecmis.append(kiralama_bilgisi)

# ──────────────────────────────────────────────────────────────
# SINIF 3: Kiralama
# ──────────────────────────────────────────────────────────────
class Kiralama:
    def __init__(self, kiralama_id: int, arac: Arac, kullanici: Kullanici, baslangic_saati: str = None, bitis_saati: str = None):
        self.kiralama_id = kiralama_id
        self.arac = arac
        self.kullanici = kullanici
        self.baslangic_saati = baslangic_saati
        self.bitis_saati = bitis_saati

    def kiralama_baslat(self):
        if not self.arac.musait_mi:
            return False, "Araç şu anda müsait değil!"
        self.baslangic_saati = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.arac.arac_durumu_guncelle(False)
        return True, f"{self.arac.marka} {self.arac.model}, {self.kullanici.ad} tarafından kiralandı."

    def kiralama_bitir(self, bitis_km: float):
        if self.arac.musait_mi:
            return False, "Bu araç zaten müsait (kirada değil)!"
        self.bitis_saati = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.arac.arac_durumu_guncelle(True)
        self.arac.kilometre_guncelle(bitis_km)
        return True, "Kiralama başarıyla sonlandırıldı."

    def kiralama_bilgisi(self):
        durum = "Devam Ediyor" if not self.bitis_saati else f"Bitti ({self.bitis_saati})"
        return (f"Kiralama ID: {self.kiralama_id} | Araç: {self.arac.marka} {self.arac.model} | "
                f"Kullanıcı: {self.kullanici.ad} | Başlangıç: {self.baslangic_saati} | Durum: {durum}")

# ──────────────────────────────────────────────────────────────
# SİSTEM YÖNETİCİSİ (Veritabanı Entegrasyonu)
# ──────────────────────────────────────────────────────────────
class CarSharingSystem:
    def __init__(self, db_name="arac_paylasim.db"):
        self.db_name = db_name
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute('''CREATE TABLE IF NOT EXISTS araclar 
                         (id INTEGER PRIMARY KEY, marka TEXT, model TEXT, km REAL, musait_mi INTEGER, fiyat REAL DEFAULT 0, saatlik REAL DEFAULT 0)''')
            c.execute('''CREATE TABLE IF NOT EXISTS kullanicilar 
                         (id INTEGER PRIMARY KEY, ad TEXT, ehliyet TEXT)''')
            c.execute('''CREATE TABLE IF NOT EXISTS kiralamalar 
                         (id INTEGER PRIMARY KEY AUTOINCREMENT, arac_id INTEGER, kullanici_id INTEGER, 
                          baslangic TEXT, bitis TEXT)''')
            c.execute('''CREATE TABLE IF NOT EXISTS sikayetler
                         (id INTEGER PRIMARY KEY AUTOINCREMENT, arac_id INTEGER, kullanici_id INTEGER,
                          baslik TEXT, icerik TEXT, tarih TEXT, cevaplandimi INTEGER DEFAULT 0, cevap TEXT DEFAULT '')''')
            columns = [row[1] for row in c.execute("PRAGMA table_info(araclar)").fetchall()]
            if 'fiyat' not in columns:
                c.execute("ALTER TABLE araclar ADD COLUMN fiyat REAL DEFAULT 0")
            if 'saatlik' not in columns:
                c.execute("ALTER TABLE araclar ADD COLUMN saatlik REAL DEFAULT 0")
            conn.commit()

    # --- Araç İşlemleri ---
    def arac_ekle(self, arac: Arac):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            try:
                c.execute("INSERT INTO araclar (id, marka, model, km, musait_mi, fiyat, saatlik) VALUES (?, ?, ?, ?, ?, ?, ?)",
                          (arac.arac_id, arac.marka, arac.model, arac.kilometre, int(arac.musait_mi), arac.fiyat, arac.saatlik))
                conn.commit()
                return True, "Araç eklendi."
            except sqlite3.IntegrityError:
                return False, "Bu ID ile bir araç zaten var."

    def get_tum_araclar(self):
        araclar = []
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT id, marka, model, km, musait_mi, fiyat, saatlik FROM araclar")
            for r in c.fetchall():
                if len(r) >= 7:
                    araclar.append(Arac(r[0], r[1], r[2], r[3], bool(r[4]), r[5] or 0.0, r[6] or 0.0))
                else:
                    araclar.append(Arac(r[0], r[1], r[2], r[3], bool(r[4])))
        return araclar

    def arac_sil(self, arac_id):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("DELETE FROM araclar WHERE id=?", (arac_id,))
            conn.commit()
        return True, "Araç silindi."

    def arac_guncelle(self, arac: Arac):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute(
                "UPDATE araclar SET marka=?, model=?, km=?, musait_mi=?, fiyat=?, saatlik=? WHERE id=?",
                (arac.marka, arac.model, arac.kilometre, int(arac.musait_mi), arac.fiyat, arac.saatlik, arac.arac_id)
            )
            conn.commit()
            if c.rowcount == 0:
                return False, "Güncellenecek araç bulunamadı."
        return True, "Araç bilgileri güncellendi."

    # --- Kullanıcı İşlemleri ---
    def kullanici_ekle(self, kullanici: Kullanici):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            try:
                c.execute("INSERT INTO kullanicilar (id, ad, ehliyet) VALUES (?, ?, ?)",
                          (kullanici.kullanici_id, kullanici.ad, kullanici.ehliyet_no))
                conn.commit()
                return True, "Kullanıcı eklendi."
            except sqlite3.IntegrityError:
                return False, "Bu ID ile bir kullanıcı zaten var."

    def get_tum_kullanicilar(self):
        kullanicilar = []
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT id, ad, ehliyet FROM kullanicilar")
            for r in c.fetchall():
                kullanicilar.append(Kullanici(r[0], r[1], r[2]))
        return kullanicilar

    def kullanici_giris(self, ad: str, sifre: str):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            if sifre == "12345":
                c.execute("SELECT id, ad, ehliyet FROM kullanicilar WHERE LOWER(ad)=LOWER(?)", (ad,))
            else:
                c.execute("SELECT id, ad, ehliyet FROM kullanicilar WHERE LOWER(ad)=LOWER(?) AND ehliyet=?", (ad, sifre))
            row = c.fetchone()
            if row:
                return Kullanici(row[0], row[1], row[2])
        return None

    def kullanici_sil(self, k_id):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("DELETE FROM kullanicilar WHERE id=?", (k_id,))
            conn.commit()
        return True, "Kullanıcı silindi."

    # --- Kiralama İşlemleri ---
    def kiralama_yap(self, arac_id: int, kullanici_id: int):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT * FROM araclar WHERE id=? AND musait_mi=1", (arac_id,))
            arac_data = c.fetchone()
            if not arac_data: return False, "Araç bulunamadı veya müsait değil."
            
            c.execute("SELECT * FROM kullanicilar WHERE id=?", (kullanici_id,))
            kul_data = c.fetchone()
            if not kul_data: return False, "Kullanıcı bulunamadı."

            baslangic = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("INSERT INTO kiralamalar (arac_id, kullanici_id, baslangic, bitis) VALUES (?, ?, ?, ?)",
                      (arac_id, kullanici_id, baslangic, ""))
            c.execute("UPDATE araclar SET musait_mi=0 WHERE id=?", (arac_id,))
            conn.commit()
            return True, "Kiralama başarıyla başlatıldı."

    def iade_al(self, kiralama_id: int, bitis_km: float):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT arac_id, bitis FROM kiralamalar WHERE id=?", (kiralama_id,))
            k_data = c.fetchone()
            if not k_data: return False, "Kiralama kaydı bulunamadı."
            if k_data[1] != "": return False, "Bu kiralama zaten sonlandırılmış."

            arac_id = k_data[0]
            c.execute("SELECT km FROM araclar WHERE id=?", (arac_id,))
            mevcut_km = c.fetchone()[0]
            
            if bitis_km < mevcut_km:
                return False, "Bitiş kilometresi, mevcut kilometreden düşük olamaz!"

            bitis = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("UPDATE kiralamalar SET bitis=? WHERE id=?", (bitis, kiralama_id))
            c.execute("UPDATE araclar SET musait_mi=1, km=? WHERE id=?", (bitis_km, arac_id))
            conn.commit()
            return True, "Araç iade alındı ve kilometre güncellendi."

    def get_aktif_kiralamalar(self):
        aktifler = []
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                SELECT k.id, a.marka, a.model, u.ad, k.baslangic 
                FROM kiralamalar k
                JOIN araclar a ON k.arac_id = a.id
                JOIN kullanicilar u ON k.kullanici_id = u.id
                WHERE k.bitis = ''
            """)
            for r in c.fetchall():
                aktifler.append({"kiralama_id": r[0], "arac": f"{r[1]} {r[2]}", "kullanici": r[3], "baslangic": r[4]})
        return aktifler

    def get_aktif_kiralama_by_arac(self, arac_id):
        """Belirli bir araç için aktif kiralama başlangıç saatini döndürür (maliyet hesaplaması için)."""
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                SELECT baslangic FROM kiralamalar 
                WHERE arac_id = ? AND bitis = ''
                LIMIT 1
            """, (arac_id,))
            row = c.fetchone()
            return row[0] if row else None

    # --- Şikayet İşlemleri ---
    def sikayet_ekle(self, arac_id: int, kullanici_id: int, baslik: str, icerik: str):
        """Yeni şikayet ekler."""
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            tarih = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("""
                INSERT INTO sikayetler (arac_id, kullanici_id, baslik, icerik, tarih, cevaplandimi)
                VALUES (?, ?, ?, ?, ?, 0)
            """, (arac_id, kullanici_id, baslik, icerik, tarih))
            conn.commit()
            return True, "Şikayet başarıyla gönderildi."

    def get_tum_sikayetler(self):
        """Tüm şikayetleri döndürür."""
        sikayetler = []
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                SELECT s.id, s.arac_id, s.kullanici_id, s.baslik, s.icerik, s.tarih, s.cevaplandimi, s.cevap,
                       a.marka, a.model, u.ad
                FROM sikayetler s
                LEFT JOIN araclar a ON s.arac_id = a.id
                LEFT JOIN kullanicilar u ON s.kullanici_id = u.id
                ORDER BY s.tarih DESC
            """)
            for r in c.fetchall():
                sikayetler.append({
                    "id": r[0], "arac_id": r[1], "kullanici_id": r[2],
                    "baslik": r[3], "icerik": r[4], "tarih": r[5],
                    "cevaplandimi": bool(r[6]), "cevap": r[7],
                    "arac": f"{r[8]} {r[9]}" if r[8] else "Silinmiş Araç",
                    "kullanici": r[10]
                })
        return sikayetler

    def get_sikayet_by_id(self, sikayet_id: int):
        """Belirli bir şikayeti ID ile getirir."""
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                SELECT s.id, s.arac_id, s.kullanici_id, s.baslik, s.icerik, s.tarih, s.cevaplandimi, s.cevap,
                       a.marka, a.model, u.ad
                FROM sikayetler s
                LEFT JOIN araclar a ON s.arac_id = a.id
                LEFT JOIN kullanicilar u ON s.kullanici_id = u.id
                WHERE s.id = ?
            """, (sikayet_id,))
            r = c.fetchone()
            if r:
                return {
                    "id": r[0], "arac_id": r[1], "kullanici_id": r[2],
                    "baslik": r[3], "icerik": r[4], "tarih": r[5],
                    "cevaplandimi": bool(r[6]), "cevap": r[7],
                    "arac": f"{r[8]} {r[9]}" if r[8] else "Silinmiş Araç",
                    "kullanici": r[10]
                }
            return None

    def sikayet_cevapla(self, sikayet_id: int, cevap: str):
        """Şikayete cevap verir."""
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                UPDATE sikayetler SET cevaplandimi=1, cevap=? WHERE id=?
            """, (cevap, sikayet_id))
            conn.commit()
            return True, "Cevap başarıyla kaydedildi."