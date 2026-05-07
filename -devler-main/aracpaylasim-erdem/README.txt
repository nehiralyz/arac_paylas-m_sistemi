# 🚗 Araç Paylaşım Sistemi (Car Sharing System)

Bu proje, **Nesne Yönelimli Programlama (OOP)** prensipleri kullanılarak Python dili ile geliştirilmiş modern bir Araç Paylaşım (Saatlik Araç Kiralama) otomasyonudur. 

Geleneksel terminal ekranlarının aksine, kullanıcı deneyimini (UX) artırmak amacıyla **PyQt6** kütüphanesi kullanılarak karanlık tema (Dark Mode) destekli, modern bir masaüstü arayüzü (GUI) tasarlanmıştır.

---

## 🛠️ Kullanılan Teknolojiler ve Mimariler

* **Programlama Dili:** Python 3.10+
* **Arayüz (GUI) Kütüphanesi:** PyQt6
* **Zaman/Tarih Yönetimi:** `datetime` (Gömülü Modül)
* **Veri Yapıları:** Listeler (List) ve Sözlükler (Dictionary)
* **Tasarım Deseni:** Nesne Yönelimli Programlama (Object-Oriented Programming)

---

## 🏗️ Proje Mimarisi (Sınıflar ve OOP Yapısı)

Proje, kodun tekrar edilebilirliğini ve modülerliğini sağlamak için 3 ana sınıf (Class) üzerinden kurgulanmıştır:

1. **`Arac` Sınıfı:** Sistemdeki araçların kimliklerini (ID, marka, model, kilometre) ve anlık müsaitlik durumlarını (Boolean) tutar.
2. **`Kullanici` Sınıfı:** Aracı kiralayan müşterilerin bilgilerini ve geçmiş kiralama kayıtlarını tutar.
3. **`Kiralama` Sınıfı:** Sistemdeki en kritik sınıftır. Araç ve Kullanıcı nesnelerini birleştirerek (Composition) kiralama işlemini başlatır ve bitirir. Başlangıç/bitiş saatlerini otomatik loglar.

> **💡 Veri Yapısı Notu:** Sistemdeki araçlar bir `List` (Liste) içinde tutulurken, o an aktif olarak kirada olan araçlar hızlı arama ve eşleştirme yapabilmek için `Dictionary` (Sözlük) yapısında tutulmaktadır.

---

## ⚙️ Kurulum ve Çalıştırma Adımları

Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki adımları izleyin:

**1. Gerekli Kütüphaneyi Kurun**
Projenin görsel arayüzünün çalışması için PyQt6 kütüphanesinin yüklü olması gerekmektedir. Terminal (veya CMD) ekranına şu komutu yazın:
```bash
pip install PyQt6