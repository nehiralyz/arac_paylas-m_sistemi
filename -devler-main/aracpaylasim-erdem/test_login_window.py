#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
from arac_paylasim_sistemi import CarSharingSystem, Arac, Kullanici

print("LoginWindow Simülasyonu")
print("=" * 60)

sistem = CarSharingSystem()
print(f"✓ Sistem oluşturuldu")

# LoginWindow._kontrol simülasyonu
kul_ad = "erdem yücesan"
sifre = "12345"

print(f"\nGiriş: '{kul_ad}' / '{sifre}'")

# Admin kontrolü
if kul_ad.lower() == "berfin" and sifre == "12345":
    print("✓ Admin girişi")
else:
    print("  Admin değil, normal kullanıcı kontrolü yapılıyor...")
    
    # Normal kullanıcı
    kullanici = sistem.kullanici_giris(kul_ad, sifre)
    if kullanici:
        print(f"✓ Giriş başarılı: {kullanici.ad} (ID: {kullanici.kullanici_id})")
        print(f"  Kullanici nesnesi: {kullanici}")
        print(f"  Nesnedeki değerler:")
        print(f"    - id: {kullanici.kullanici_id}")
        print(f"    - ad: {kullanici.ad}")
        print(f"    - ehliyet: {kullanici.ehliyet_no}")
    else:
        print(f"✗ Giriş başarısız")
        print(f"  None döndü!")

print("\n" + "=" * 60)
