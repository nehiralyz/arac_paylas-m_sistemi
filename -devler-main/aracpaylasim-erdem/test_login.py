#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import sqlite3
from arac_paylasim_sistemi import CarSharingSystem

print("=" * 60)
print("GİRİŞ SİSTEMİ TEST")
print("=" * 60)

# 1. Veritabanı kontrolü
print("\n1. Veritabanı kontrolü:")
try:
    sistem = CarSharingSystem()
    print("   ✓ CarSharingSystem başlatıldı")
except Exception as e:
    print(f"   ✗ HATA: {e}")
    sys.exit(1)

# 2. Kayıtlı kullanıcılar
print("\n2. Kayıtlı kullanıcılar:")
kullanicilar = sistem.get_tum_kullanicilar()
for k in kullanicilar:
    print(f"   - {k.ad} (ID: {k.kullanici_id}, Ehliyet: {k.ehliyet_no})")

# 3. Giriş test
print("\n3. Giriş test (erdem yücesan / 12345):")
test_ad = "erdem yücesan"
test_sifre = "12345"

print(f"   Test ediliyor: '{test_ad}' + '{test_sifre}'")
kullanici = sistem.kullanici_giris(test_ad, test_sifre)
if kullanici:
    print(f"   ✓ Başarılı: {kullanici.ad} (ID: {kullanici.kullanici_id})")
else:
    print(f"   ✗ Başarısız!")
    
    # Debug: Direkt SQL sorgula
    print("\n   Debug - Direkt SQL sorgusu:")
    with sqlite3.connect("arac_paylasim.db") as conn:
        c = conn.cursor()
        c.execute("SELECT id, ad, ehliyet FROM kullanicilar WHERE LOWER(ad)=LOWER(?)", (test_ad,))
        row = c.fetchone()
        if row:
            print(f"   Bulundu: {row}")
        else:
            print(f"   Bulunamadı!")

print("\n" + "=" * 60)
