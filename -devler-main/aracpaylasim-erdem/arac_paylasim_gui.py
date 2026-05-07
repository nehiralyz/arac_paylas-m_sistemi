"""
============================================================
  ARAÇ PAYLAŞIM SİSTEMİ — PyQt5 Arayüzü (AÇILIR MENÜLÜ)
============================================================
"""

import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget, QTableWidgetItem, QFrame,
    QStackedWidget, QHeaderView, QLineEdit, QGridLayout,
    QSpinBox, QDoubleSpinBox, QMessageBox, QAbstractItemView, 
    QGraphicsDropShadowEffect, QDialog, QComboBox, QTextEdit, QScrollArea
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor, QPalette
from datetime import datetime

from arac_paylasim_sistemi import CarSharingSystem, Arac, Kullanici

# ══════════════════════════════════════════════════════════
#  RENK PALETİ (MODERN SOFT BLUE/SLATE TEMA)
# ══════════════════════════════════════════════════════════
C = {
    "bg":        "#f8f9fa", "sidebar":   "#2d3748", "card":      "#ffffff",
    "border":    "#e2e8f0", "accent":    "#4a5568", "accent2":   "#2d3748",
    "success":   "#48bb78", "warning":   "#ed8936", "danger":    "#f56565",
    "text":      "#2d3436", "text_sub":  "#718096", "text_dim":  "#a0aec0",
    "row_alt":   "#f7fafc", "row_sel":   "#edf2f7", "input_bg":  "#ffffff",
    "badge_bg":  "#e6fffa", "badge_success": "#38a169", "badge_danger": "#e53e3e",
}

def card_ss(): return f"background:{C['card']}; border:1px solid {C['border']}; border-radius:20px;"
def btn_primary_ss(): return f"QPushButton{{background:{C['accent']};color:#fff;border:none;border-radius:12px;padding:12px 24px;font-weight:600;font-size:12px;font-family:'Segoe UI Semibold';}} QPushButton:hover{{background:{C['accent2']};}} QPushButton:pressed{{background:{C['accent2']};}}"
def btn_success_ss(): return f"QPushButton{{background:{C['success']};color:#fff;border:none;border-radius:12px;padding:12px 24px;font-weight:600;font-size:12px;font-family:'Segoe UI Semibold';}} QPushButton:hover{{background:#38a169;}} QPushButton:pressed{{background:#38a169;}}"
def btn_danger_ss(): return f"QPushButton{{background:{C['danger']};color:#fff;border:none;border-radius:12px;padding:12px 24px;font-weight:600;font-size:12px;font-family:'Segoe UI Semibold';}} QPushButton:hover{{background:#e53e3e;}} QPushButton:pressed{{background:#e53e3e;}}"
def input_ss(): return f"QLineEdit,QSpinBox,QDoubleSpinBox,QComboBox{{background:{C['input_bg']};color:{C['text']};border:2px solid {C['border']};border-radius:12px;padding:12px 16px;font-size:12px;font-family:'Segoe UI';}} QLineEdit:focus,QSpinBox:focus,QDoubleSpinBox:focus,QComboBox:focus{{border-color:{C['accent']};}}"

TABLE_SS = f"""
    QTableWidget{{
        background:{C['card']};
        color:{C['text']};
        border:none;
        border-radius:16px;
        gridline-color:{C['border']};
        selection-background-color:{C['row_sel']};
        alternate-background-color:{C['row_alt']};
        padding:8px;
    }}
    QTableWidget::item{{
        padding:16px 20px;
        border-bottom:1px solid {C['border']};
        border-left:none;
        border-right:none;
        border-top:none;
        font-size:12px;
        font-family:'Segoe UI';
    }}
    QTableWidget::item:hover{{
        background:{C['row_sel']};
    }}
    QTableWidget::item:selected{{
        background:{C['row_sel']};
        color:{C['text']};
    }}
    QHeaderView::section{{
        background:{C['card']};
        color:{C['text']};
        padding:16px 20px;
        border:none;
        border-bottom:3px solid {C['accent']};
        font-weight:700;
        font-size:13px;
        font-family:'Segoe UI Semibold';
        text-transform:uppercase;
        letter-spacing:0.5px;
    }}
    QHeaderView::section:hover{{
        background:{C['row_alt']};
    }}
"""

def shadow(widget):
    fx = QGraphicsDropShadowEffect(widget); fx.setBlurRadius(20); fx.setColor(QColor(0,0,0, 30)); fx.setOffset(0, 4)
    widget.setGraphicsEffect(fx)

def create_status_badge(text, is_available):
    """Modern badge widget oluştur"""
    badge = QFrame()
    badge.setStyleSheet(f"""
        QFrame{{
            background:{C['badge_bg'] if is_available else '#fed7d7'};
            border:1px solid {C['badge_success'] if is_available else C['badge_danger']};
            border-radius:12px;
            padding:4px 8px;
        }}
    """)
    
    layout = QHBoxLayout(badge)
    layout.setContentsMargins(6, 2, 8, 2)
    layout.setSpacing(4)
    
    # Nokta göstergesi
    dot = QLabel("●")
    dot.setStyleSheet(f"color:{C['badge_success'] if is_available else C['badge_danger']};font-size:8px;")
    layout.addWidget(dot)
    
    # Metin
    label = QLabel(text)
    label.setStyleSheet(f"color:{C['text']};font-size:11px;font-weight:500;border:none;")
    layout.addWidget(label)
    
    return badge

# ══════════════════════════════════════════════════════════
#  GİRİŞ EKRANI
# ══════════════════════════════════════════════════════════
class LoginWindow(QDialog):
    def __init__(self, sistem: CarSharingSystem):
        super().__init__()
        self.sistem = sistem
        self.kullanici = None
        self.is_admin = False
        self.setWindowTitle("Sisteme Giriş - Araç Paylaşım")
        self.setFixedSize(350, 450); self.setStyleSheet(f"QDialog{{background:{C['bg']};}}")
        self._build_ui()

    def _build_ui(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(50, 50, 50, 50); lay.setSpacing(20)
        lbl_icon = QLabel("🚗"); lbl_icon.setAlignment(Qt.AlignCenter); lbl_icon.setStyleSheet(f"font-size: 60px; color:{C['accent']};margin-bottom:10px;")
        lay.addWidget(lbl_icon)
        lbl_title = QLabel("Araç Paylaşım\nSistemi"); lbl_title.setAlignment(Qt.AlignCenter)
        lbl_title.setStyleSheet(f"font-size: 24px; font-weight: bold; color:{C['text']}; margin-bottom: 30px;font-family:'Segoe UI Semibold';line-height:1.2;")
        lay.addWidget(lbl_title)

        form = QFrame(); form.setStyleSheet(card_ss()); shadow(form)
        flay = QVBoxLayout(form); flay.setContentsMargins(30, 35, 30, 35); flay.setSpacing(18)

        lbl_user = QLabel("Kullanıcı Adı"); lbl_user.setStyleSheet(f"color:{C['text']};font-size:12px;font-weight:600;font-family:'Segoe UI Semibold';")
        self.inp_kullanici = QLineEdit(); self.inp_kullanici.setPlaceholderText("Adınızı ve soyadınızı girin"); self.inp_kullanici.setStyleSheet(input_ss())
        self.inp_kullanici.setFixedHeight(40)

        lbl_pass = QLabel("Şifre"); lbl_pass.setStyleSheet(f"color:{C['text']};font-size:12px;font-weight:600;font-family:'Segoe UI Semibold';")
        self.inp_sifre = QLineEdit(); self.inp_sifre.setPlaceholderText("Şifrenizi girin"); self.inp_sifre.setEchoMode(QLineEdit.Password); self.inp_sifre.setStyleSheet(input_ss())
        self.inp_sifre.setFixedHeight(40)
        
        lbl_info = QLabel("💡 Kayıtlı kullanıcılar kullanıcı adı ve şifre ile giriş yapabilir."); lbl_info.setStyleSheet(f"color:{C['text_sub']};font-size:11px;font-family:'Segoe UI';text-align:center;")
        lbl_info.setWordWrap(True)

        flay.addWidget(lbl_user)
        flay.addWidget(self.inp_kullanici)
        flay.addWidget(lbl_pass)
        flay.addWidget(self.inp_sifre)
        flay.addSpacing(10)
        flay.addWidget(lbl_info)
        btn_giris = QPushButton("🚀 Sisteme Giriş"); btn_giris.setStyleSheet(btn_primary_ss()); btn_giris.clicked.connect(self._kontrol)
        btn_giris.setFixedHeight(42)
        flay.addWidget(btn_giris)
        lay.addWidget(form); lay.addStretch()

    def _kontrol(self):
        kul_ad = self.inp_kullanici.text().strip()
        sifre = self.inp_sifre.text().strip()
        
        if not kul_ad:
            QMessageBox.warning(self, "Hata", "Lütfen kullanıcı adını yazın.")
            return
        if not sifre:
            QMessageBox.warning(self, "Hata", "Lütfen şifreyi yazın.")
            return
            
        if kul_ad.lower() == "berfin" and sifre == "12345":
            self.is_admin = True
            self.accept()
            return

        kullanici = self.sistem.kullanici_giris(kul_ad, sifre)
        if kullanici:
            self.kullanici = kullanici
            self.accept()
        else:
            QMessageBox.warning(self, "Hata", f"'{kul_ad}' adında kullanıcı bulunamadı veya şifre yanlış.\nŞifreyi 12345 olarak girin.")
            self.inp_sifre.clear()

# ══════════════════════════════════════════════════════════
#  BİLEŞENLER
# ══════════════════════════════════════════════════════════
class SideBtn(QPushButton):
    def __init__(self, metin, parent=None):
        super().__init__(metin, parent)
        self.setCheckable(True); self.setFixedHeight(55); self.setCursor(Qt.PointingHandCursor); self._refresh(False)

    def _refresh(self, aktif):
        if aktif:
            self.setStyleSheet(f"""
                QPushButton{{
                    background:{C['accent']};
                    color:#fff;
                    border:none;
                    border-radius:12px;
                    text-align:left;
                    padding:15px 20px;
                    margin:2px 12px;
                    font-weight:600;
                    font-size:13px;
                    font-family:'Segoe UI Semibold';
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton{{
                    background:transparent;
                    color:{C['text_dim']};
                    border:none;
                    border-radius:12px;
                    text-align:left;
                    padding:15px 20px;
                    margin:2px 12px;
                    font-size:13px;
                    font-family:'Segoe UI';
                }}
                QPushButton:hover{{
                    color:#fff;
                    background:rgba(74, 85, 104, 0.2);
                }}
            """)
    def setChecked(self, v): super().setChecked(v); self._refresh(v)

class KpiCard(QFrame):
    def __init__(self, baslik, deger, renk):
        super().__init__()
        self.setFixedHeight(110); self.setStyleSheet(f"QFrame{{background:{C['card']};border:1px solid {C['border']};border-radius:16px;border-left:5px solid {renk};}}"); shadow(self)
        lay = QVBoxLayout(self); lay.setContentsMargins(24, 20, 24, 20); lay.setSpacing(8)
        lbl_t = QLabel(baslik.upper()); lbl_t.setStyleSheet(f"color:{C['text_sub']};font-size:11px;font-weight:700;font-family:'Segoe UI Semibold';background:transparent;text-transform:uppercase;letter-spacing:0.5px;")
        lbl_v = QLabel(str(deger)); lbl_v.setStyleSheet(f"color:{renk};font-size:32px;font-weight:800;font-family:'Segoe UI Semibold';background:transparent;")
        lay.addWidget(lbl_t); lay.addWidget(lbl_v)

# ══════════════════════════════════════════════════════════
#  SAYFALAR
# ══════════════════════════════════════════════════════════
class DashboardPage(QWidget):
    def __init__(self, sistem: CarSharingSystem):
        super().__init__(); self.sistem = sistem; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("📊  Sistem Özeti"); lbl.setStyleSheet(f"color:{C['text']};font-size:24px;font-weight:bold;font-family:'Segoe UI Semibold';")
        lay.addWidget(lbl)
        
        self.kpi_row = QHBoxLayout(); lay.addLayout(self.kpi_row)
        
        sub = QLabel("Şu An Aktif Kiralamalar"); sub.setStyleSheet(f"color:{C['text_sub']};font-weight:bold;margin-top:10px;")
        lay.addWidget(sub)

        self.tablo = QTableWidget(); self.tablo.setColumnCount(4); self.tablo.setHorizontalHeaderLabels(["Kira ID", "Araç", "Kullanıcı", "Başlangıç Saati"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tablo.verticalHeader().setVisible(False); self.tablo.setAlternatingRowColors(True)
        self.tablo.setStyleSheet(TABLE_SS); lay.addWidget(self.tablo)
        self.refresh()

    def refresh(self):
        araclar = self.sistem.get_tum_araclar()
        kullanicilar = self.sistem.get_tum_kullanicilar()
        aktifler = self.sistem.get_aktif_kiralamalar()
        
        musait_sayisi = sum(1 for a in araclar if a.musait_mi)

        while self.kpi_row.count():
            item = self.kpi_row.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        self.kpi_row.addWidget(KpiCard("Toplam Araç", len(araclar), C['accent']))
        self.kpi_row.addWidget(KpiCard("Müsait Araç", musait_sayisi, C['success']))
        self.kpi_row.addWidget(KpiCard("Aktif Kiralama", len(aktifler), C['warning']))
        self.kpi_row.addWidget(KpiCard("Toplam Kullanıcı", len(kullanicilar), C['text_sub']))

        self.tablo.setRowCount(0)
        for k in aktifler:
            r = self.tablo.rowCount(); self.tablo.insertRow(r)
            self.tablo.setItem(r, 0, QTableWidgetItem(str(k["kiralama_id"])))
            self.tablo.setItem(r, 1, QTableWidgetItem(k["arac"]))
            self.tablo.setItem(r, 2, QTableWidgetItem(k["kullanici"]))
            self.tablo.setItem(r, 3, QTableWidgetItem(k["baslangic"]))

class AracPage(QWidget):
    def __init__(self, sistem: CarSharingSystem, dashboard: DashboardPage):
        super().__init__(); self.sistem = sistem; self.dashboard = dashboard; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("🚗  Araç Yönetimi"); lbl.setStyleSheet(f"color:{C['text']};font-size:24px;font-weight:bold;font-family:'Segoe UI Semibold';")
        lay.addWidget(lbl)

        self.inp_ara = QLineEdit(); self.inp_ara.setPlaceholderText("Araçları marka/model ile ara..."); self.inp_ara.setStyleSheet(input_ss())
        self.inp_ara.textChanged.connect(self.refresh)
        search_frame = QFrame(); search_frame.setStyleSheet(card_ss()); shadow(search_frame)
        search_layout = QHBoxLayout(search_frame); search_layout.setContentsMargins(15, 15, 15, 15); search_layout.setSpacing(10)
        search_layout.addWidget(QLabel("Araç Ara:")); search_layout.addWidget(self.inp_ara)
        lay.addWidget(search_frame)

        f = QFrame(); f.setStyleSheet(card_ss()); shadow(f); fl = QHBoxLayout(f)
        self.inp_id = QSpinBox(); self.inp_id.setRange(1, 9999); self.inp_id.setStyleSheet(input_ss())
        self.inp_marka = QLineEdit(); self.inp_marka.setPlaceholderText("Marka"); self.inp_marka.setStyleSheet(input_ss())
        self.inp_model = QLineEdit(); self.inp_model.setPlaceholderText("Model"); self.inp_model.setStyleSheet(input_ss())
        self.inp_km = QDoubleSpinBox(); self.inp_km.setRange(0, 999999); self.inp_km.setMaximum(999999); self.inp_km.setStyleSheet(input_ss())
        self.inp_fiyat = QDoubleSpinBox(); self.inp_fiyat.setPrefix("₺ "); self.inp_fiyat.setRange(0, 10000); self.inp_fiyat.setDecimals(2); self.inp_fiyat.setStyleSheet(input_ss())
        self.inp_saatlik = QDoubleSpinBox(); self.inp_saatlik.setPrefix("₺ "); self.inp_saatlik.setRange(0, 1000); self.inp_saatlik.setDecimals(2); self.inp_saatlik.setStyleSheet(input_ss())
        
        btn_ekle = QPushButton("Ekle"); btn_ekle.setStyleSheet(btn_success_ss()); btn_ekle.clicked.connect(self._ekle)
        btn_guncelle = QPushButton("Güncelle"); btn_guncelle.setStyleSheet(btn_primary_ss()); btn_guncelle.clicked.connect(self._guncelle)
        btn_sil = QPushButton("Sil"); btn_sil.setStyleSheet(btn_danger_ss()); btn_sil.clicked.connect(self._sil)
        
        fl.addWidget(QLabel("ID:")); fl.addWidget(self.inp_id); fl.addWidget(self.inp_marka); fl.addWidget(self.inp_model)
        fl.addWidget(QLabel("KM:")); fl.addWidget(self.inp_km); fl.addWidget(QLabel("Fiyat:")); fl.addWidget(self.inp_fiyat); fl.addWidget(QLabel("Saatlik:")); fl.addWidget(self.inp_saatlik)
        fl.addWidget(btn_ekle); fl.addWidget(btn_guncelle); fl.addWidget(btn_sil)
        lay.addWidget(f)

        self.tablo = QTableWidget(); self.tablo.setColumnCount(7); self.tablo.setHorizontalHeaderLabels(["Araç ID", "Marka", "Model", "Kilometre", "Durum", "Fiyat", "Saatlik Ücret"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tablo.verticalHeader().setVisible(False); self.tablo.setStyleSheet(TABLE_SS)
        self.tablo.itemSelectionChanged.connect(self._satir_secildi)
        lay.addWidget(self.tablo); self.refresh()

    def refresh(self):
        filtre = self.inp_ara.text().lower().strip()
        self.tablo.setRowCount(0)
        for a in self.sistem.get_tum_araclar():
            text = f"{a.arac_id} {a.marka} {a.model}".lower()
            if filtre and filtre not in text:
                continue
            r = self.tablo.rowCount(); self.tablo.insertRow(r)
            self.tablo.setItem(r, 0, QTableWidgetItem(str(a.arac_id)))
            self.tablo.setItem(r, 1, QTableWidgetItem(a.marka)); self.tablo.setItem(r, 2, QTableWidgetItem(a.model))
            self.tablo.setItem(r, 3, QTableWidgetItem(f"{a.kilometre} km"))
            
            # Modern badge-style durum göstergesi
            durum_text = "● Müsait" if a.musait_mi else "● Kirada"
            durum_color = C['badge_success'] if a.musait_mi else C['badge_danger']
            durum = QTableWidgetItem(durum_text)
            durum.setForeground(QColor(durum_color))
            durum.setFont(QFont("Segoe UI Semibold", 10))
            self.tablo.setItem(r, 4, durum)
            
            self.tablo.setItem(r, 5, QTableWidgetItem(f"{a.fiyat:.2f} ₺"))
            self.tablo.setItem(r, 6, QTableWidgetItem(f"{a.saatlik:.2f} ₺"))

    def _ekle(self):
        if not self.inp_marka.text() or not self.inp_model.text(): return QMessageBox.warning(self, "Hata", "Marka ve Model boş olamaz!")
        a = Arac(
            self.inp_id.value(), self.inp_marka.text(), self.inp_model.text(),
            self.inp_km.value(), True, self.inp_fiyat.value(), self.inp_saatlik.value()
        )
        ok, msg = self.sistem.arac_ekle(a)
        if ok: self.refresh(); self.dashboard.refresh()
        else: QMessageBox.warning(self, "Hata", msg)

    def _satir_secildi(self):
        selected = self.tablo.selectedItems()
        if not selected:
            return
        row = selected[0].row()
        self.inp_id.setValue(int(self.tablo.item(row, 0).text()))
        self.inp_marka.setText(self.tablo.item(row, 1).text())
        self.inp_model.setText(self.tablo.item(row, 2).text())
        km_text = self.tablo.item(row, 3).text().replace(" km", "")
        self.inp_km.setValue(float(km_text))
        fiyat_text = self.tablo.item(row, 5).text().replace(" ₺", "")
        self.inp_fiyat.setValue(float(fiyat_text))
        saatlik_text = self.tablo.item(row, 6).text().replace(" ₺", "")
        self.inp_saatlik.setValue(float(saatlik_text))

    def _guncelle(self):
        row = self.tablo.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Hata", "Güncellemek için bir araç seçin.")
            return
        if not self.inp_marka.text() or not self.inp_model.text():
            return QMessageBox.warning(self, "Hata", "Marka ve Model boş olamaz!")
        arac = Arac(
            self.inp_id.value(), self.inp_marka.text(), self.inp_model.text(),
            self.inp_km.value(), True, self.inp_fiyat.value(), self.inp_saatlik.value()
        )
        ok, msg = self.sistem.arac_guncelle(arac)
        if ok:
            QMessageBox.information(self, "Başarılı", msg)
            self.refresh(); self.dashboard.refresh()
        else:
            QMessageBox.warning(self, "Hata", msg)

    def _sil(self):
        self.sistem.arac_sil(self.inp_id.value())
        self.refresh(); self.dashboard.refresh()

class KullaniciPage(QWidget):
    def __init__(self, sistem: CarSharingSystem):
        super().__init__(); self.sistem = sistem; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("👤  Kullanıcı Yönetimi"); lbl.setStyleSheet(f"color:{C['text']};font-size:24px;font-weight:bold;font-family:'Segoe UI Semibold';")
        lay.addWidget(lbl)

        self.inp_ara = QLineEdit(); self.inp_ara.setPlaceholderText("Kullanıcıları ad veya ehliyet ile ara..."); self.inp_ara.setStyleSheet(input_ss())
        self.inp_ara.textChanged.connect(self.refresh)
        search_frame = QFrame(); search_frame.setStyleSheet(card_ss()); shadow(search_frame)
        search_layout = QHBoxLayout(search_frame); search_layout.setContentsMargins(15, 15, 15, 15); search_layout.setSpacing(10)
        search_layout.addWidget(QLabel("Kullanıcı Ara:")); search_layout.addWidget(self.inp_ara)
        lay.addWidget(search_frame)

        f = QFrame(); f.setStyleSheet(card_ss()); shadow(f); fl = QHBoxLayout(f)
        self.inp_id = QSpinBox(); self.inp_id.setRange(1, 9999); self.inp_id.setStyleSheet(input_ss())
        self.inp_ad = QLineEdit(); self.inp_ad.setPlaceholderText("Ad Soyad"); self.inp_ad.setStyleSheet(input_ss())
        self.inp_ehliyet = QLineEdit(); self.inp_ehliyet.setPlaceholderText("Ehliyet No"); self.inp_ehliyet.setStyleSheet(input_ss())
        
        btn_ekle = QPushButton("Ekle"); btn_ekle.setStyleSheet(btn_success_ss()); btn_ekle.clicked.connect(self._ekle)
        btn_sil = QPushButton("Sil"); btn_sil.setStyleSheet(btn_danger_ss()); btn_sil.clicked.connect(self._sil)
        
        fl.addWidget(QLabel("ID:")); fl.addWidget(self.inp_id); fl.addWidget(self.inp_ad); fl.addWidget(self.inp_ehliyet)
        fl.addWidget(btn_ekle); fl.addWidget(btn_sil)
        lay.addWidget(f)

        self.tablo = QTableWidget(); self.tablo.setColumnCount(3); self.tablo.setHorizontalHeaderLabels(["ID", "Ad Soyad", "Ehliyet No"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tablo.verticalHeader().setVisible(False); self.tablo.setStyleSheet(TABLE_SS)
        lay.addWidget(self.tablo); self.refresh()

    def refresh(self):
        filtre = self.inp_ara.text().lower().strip()
        self.tablo.setRowCount(0)
        for k in self.sistem.get_tum_kullanicilar():
            text = f"{k.kullanici_id} {k.ad} {k.ehliyet_no}".lower()
            if filtre and filtre not in text:
                continue
            r = self.tablo.rowCount(); self.tablo.insertRow(r)
            self.tablo.setItem(r, 0, QTableWidgetItem(str(k.kullanici_id)))
            self.tablo.setItem(r, 1, QTableWidgetItem(k.ad)); self.tablo.setItem(r, 2, QTableWidgetItem(k.ehliyet_no))

    def _ekle(self):
        if not self.inp_ad.text() or not self.inp_ehliyet.text(): return QMessageBox.warning(self, "Hata", "Tüm alanları doldurun!")
        k = Kullanici(self.inp_id.value(), self.inp_ad.text(), self.inp_ehliyet.text())
        ok, msg = self.sistem.kullanici_ekle(k)
        if ok: self.refresh()
        else: QMessageBox.warning(self, "Hata", msg)

    def _sil(self):
        self.sistem.kullanici_sil(self.inp_id.value()); self.refresh()

class KiralamaPage(QWidget):
    def __init__(self, sistem: CarSharingSystem, dashboard: DashboardPage, araclar: AracPage):
        super().__init__(); self.sistem = sistem; self.dashboard = dashboard; self.araclar = araclar; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("🔑  Kiralama İşlemleri"); lbl.setStyleSheet(f"color:{C['text']};font-size:24px;font-weight:bold;font-family:'Segoe UI Semibold';")
        lay.addWidget(lbl)

        hlay = QHBoxLayout()
        # Kiralama Başlat Formu (AÇILIR MENÜ EKLENDİ) ⭐
        f1 = QFrame(); f1.setStyleSheet(card_ss()); shadow(f1); l1 = QVBoxLayout(f1)
        l1.addWidget(QLabel("Kiralama Başlat (Sadece Müsait Araçlar)"))
        
        self.cmb_arac = QComboBox(); self.cmb_arac.setStyleSheet(input_ss())
        self.cmb_kul = QComboBox(); self.cmb_kul.setStyleSheet(input_ss())
        
        btn_baslat = QPushButton("Kiralamayı Başlat"); btn_baslat.setStyleSheet(btn_success_ss()); btn_baslat.clicked.connect(self._baslat)
        
        l1.addWidget(QLabel("Kiralanacak Araç:")); l1.addWidget(self.cmb_arac)
        l1.addWidget(QLabel("Kiralayan Kişi:")); l1.addWidget(self.cmb_kul)
        l1.addWidget(btn_baslat); hlay.addWidget(f1)

        # İade Al Formu (AÇILIR MENÜ EKLENDİ) ⭐
        f2 = QFrame(); f2.setStyleSheet(card_ss()); shadow(f2); l2 = QVBoxLayout(f2)
        l2.addWidget(QLabel("Araç İade Al (Aktif Kiralamalar)"))
        
        self.cmb_kira = QComboBox(); self.cmb_kira.setStyleSheet(input_ss())
        self.i_km = QDoubleSpinBox(); self.i_km.setPrefix("Güncel KM: "); self.i_km.setRange(0,999999); self.i_km.setStyleSheet(input_ss())
        
        btn_bitir = QPushButton("İade Al & Bitir"); btn_bitir.setStyleSheet(btn_danger_ss()); btn_bitir.clicked.connect(self._bitir)
        btn_yenile = QPushButton("Yenile"); btn_yenile.setStyleSheet(btn_primary_ss()); btn_yenile.clicked.connect(self.refresh)
        
        l2.addWidget(QLabel("Devam Eden Kiralama:")); l2.addWidget(self.cmb_kira)
        l2.addWidget(self.i_km); l2.addWidget(btn_bitir); l2.addWidget(btn_yenile); hlay.addWidget(f2)
        
        lay.addLayout(hlay)

        self.tablo = QTableWidget(); self.tablo.setColumnCount(4)
        self.tablo.setHorizontalHeaderLabels(["Kira ID", "Araç", "Kullanıcı", "Başlangıç Saati"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch);
        self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tablo.verticalHeader().setVisible(False)
        self.tablo.setStyleSheet(TABLE_SS)
        lay.addWidget(self.tablo)

        lay.addStretch()
        self.refresh()

    def refresh(self):
        """Açılır menülerin içeriğini veritabanından çekerek günceller."""
        self.cmb_arac.clear()
        self.cmb_kul.clear()
        self.cmb_kira.clear()
        self.tablo.setRowCount(0)

        # Müsait araçları combobox'a ekle
        for a in self.sistem.get_tum_araclar():
            if a.musait_mi:
                self.cmb_arac.addItem(f"{a.marka} {a.model} (ID: {a.arac_id})", a.arac_id)
                
        # Tüm kullanıcıları combobox'a ekle
        for k in self.sistem.get_tum_kullanicilar():
            self.cmb_kul.addItem(f"{k.ad} (Ehliyet: {k.ehliyet_no})", k.kullanici_id)
            
        # Aktif kiralamaları combobox'a ekle
        aktif = self.sistem.get_aktif_kiralamalar()
        for kira in aktif:
            self.cmb_kira.addItem(f"{kira['arac']} - {kira['kullanici']}", kira['kiralama_id'])

        for kira in aktif:
            r = self.tablo.rowCount(); self.tablo.insertRow(r)
            self.tablo.setItem(r, 0, QTableWidgetItem(str(kira['kiralama_id'])))
            self.tablo.setItem(r, 1, QTableWidgetItem(kira['arac']))
            self.tablo.setItem(r, 2, QTableWidgetItem(kira['kullanici']))
            self.tablo.setItem(r, 3, QTableWidgetItem(kira['baslangic']))

    def _baslat(self):
        arac_id = self.cmb_arac.currentData()
        kul_id = self.cmb_kul.currentData()
        
        if arac_id is None or kul_id is None:
            QMessageBox.warning(self, "Uyarı", "Lütfen listeden geçerli bir araç ve kullanıcı seçin.")
            return
            
        ok, msg = self.sistem.kiralama_yap(arac_id, kul_id)
        QMessageBox.information(self, "Sistem", msg)
        if ok:
            self.dashboard.refresh(); self.araclar.refresh(); self.refresh()

    def _bitir(self):
        kira_id = self.cmb_kira.currentData()
        if kira_id is None:
            QMessageBox.warning(self, "Uyarı", "İade alınacak aktif bir kiralama seçmediniz.")
            return
            
        ok, msg = self.sistem.iade_al(kira_id, self.i_km.value())
        QMessageBox.information(self, "Sistem", msg)
        if ok:
            self.dashboard.refresh(); self.araclar.refresh(); self.refresh()
            self.i_km.setValue(0)

class ShikayetPage(QWidget):
    def __init__(self, sistem: CarSharingSystem):
        super().__init__(); self.sistem = sistem; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("💬  Şikayet Yönetimi"); lbl.setStyleSheet(f"color:{C['text']};font-size:24px;font-weight:bold;font-family:'Segoe UI Semibold';")
        lay.addWidget(lbl)

        # Seçili şikayet detayları paneli
        detail_frame = QFrame(); detail_frame.setStyleSheet(card_ss()); shadow(detail_frame); detail_lay = QVBoxLayout(detail_frame)
        detail_lay.setContentsMargins(20, 20, 20, 20); detail_lay.setSpacing(15)
        
        detail_lay.addWidget(QLabel("Seçili Şikayet Detayları:"))
        
        grid = QGridLayout()
        self.lbl_baslik = QLabel("Başlık: -"); self.lbl_baslik.setStyleSheet(f"color:{C['text']};font-weight:bold;")
        self.lbl_kullanici = QLabel("Kullanıcı: -"); self.lbl_arac = QLabel("Araç: -")
        self.lbl_tarih = QLabel("Tarih: -"); self.lbl_durum = QLabel("Durum: Cevap Bekleniyor");
        
        grid.addWidget(self.lbl_baslik, 0, 0, 1, 2); grid.addWidget(self.lbl_durum, 0, 2)
        grid.addWidget(self.lbl_kullanici, 1, 0); grid.addWidget(self.lbl_arac, 1, 1); grid.addWidget(self.lbl_tarih, 1, 2)
        detail_lay.addLayout(grid)
        
        self.txt_sikayet_icerik = QTextEdit(); self.txt_sikayet_icerik.setReadOnly(True); self.txt_sikayet_icerik.setMaximumHeight(100)
        self.txt_sikayet_icerik.setStyleSheet(f"QTextEdit{{background:{C['input_bg']};border:1px solid {C['border']};border-radius:8px;padding:8px;}}")
        detail_lay.addWidget(QLabel("İçerik:"))
        detail_lay.addWidget(self.txt_sikayet_icerik)
        
        cevap_lay = QHBoxLayout()
        self.txt_cevap = QTextEdit(); self.txt_cevap.setPlaceholderText("Cevabınızı yazın..."); self.txt_cevap.setMaximumHeight(100)
        self.txt_cevap.setStyleSheet(f"QTextEdit{{background:{C['input_bg']};border:1px solid {C['border']};border-radius:8px;padding:8px;}}")
        btn_cevapla = QPushButton("✓ Cevapla"); btn_cevapla.setStyleSheet(btn_success_ss()); btn_cevapla.clicked.connect(self._cevapla)
        cevap_lay.addWidget(QLabel("Cevap:")); cevap_lay.addWidget(self.txt_cevap); cevap_lay.addWidget(btn_cevapla)
        detail_lay.addLayout(cevap_lay)
        
        lay.addWidget(detail_frame)

        # Şikayetler tablosu
        self.tablo = QTableWidget(); self.tablo.setColumnCount(5)
        self.tablo.setHorizontalHeaderLabels(["ID", "Kullanıcı", "Araç", "Başlık", "Durum"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tablo.verticalHeader().setVisible(False)
        self.tablo.setStyleSheet(TABLE_SS)
        self.tablo.itemSelectionChanged.connect(self._sikayet_secildi)
        lay.addWidget(self.tablo)
        
        self.current_sikayet_id = None
        self.refresh()

    def refresh(self):
        self.tablo.setRowCount(0)
        sikayetler = self.sistem.get_tum_sikayetler()
        for s in sikayetler:
            r = self.tablo.rowCount(); self.tablo.insertRow(r)
            self.tablo.setItem(r, 0, QTableWidgetItem(str(s['id'])))
            self.tablo.setItem(r, 1, QTableWidgetItem(s['kullanici'] or '-'))
            self.tablo.setItem(r, 2, QTableWidgetItem(s['arac']))
            self.tablo.setItem(r, 3, QTableWidgetItem(s['baslik']))
            durum = "✓ Cevaplandı" if s['cevaplandimi'] else "⏳ Bekleniyor"
            item = QTableWidgetItem(durum)
            item.setForeground(QColor(C['success']) if s['cevaplandimi'] else QColor(C['warning']))
            self.tablo.setItem(r, 4, item)

    def _sikayet_secildi(self):
        selected = self.tablo.selectedItems()
        if not selected:
            return
        sikayet_id = int(self.tablo.item(selected[0].row(), 0).text())
        self.current_sikayet_id = sikayet_id
        
        s = self.sistem.get_sikayet_by_id(sikayet_id)
        if s:
            self.lbl_baslik.setText(f"Başlık: {s['baslik']}")
            self.lbl_kullanici.setText(f"Kullanıcı: {s['kullanici']}")
            self.lbl_arac.setText(f"Araç: {s['arac']}")
            self.lbl_tarih.setText(f"Tarih: {s['tarih']}")
            self.lbl_durum.setText(f"Durum: {'✓ Cevaplandı' if s['cevaplandimi'] else '⏳ Bekleniyor'}")
            self.lbl_durum.setStyleSheet(f"color:{C['success']};font-weight:bold;" if s['cevaplandimi'] else f"color:{C['warning']};font-weight:bold;")
            self.txt_sikayet_icerik.setText(s['icerik'])
            self.txt_cevap.setText(s['cevap'] if s['cevap'] else "")
            self.txt_cevap.setReadOnly(s['cevaplandimi'])

    def _cevapla(self):
        if self.current_sikayet_id is None:
            QMessageBox.warning(self, "Uyarı", "Lütfen cevaplamak için bir şikayet seçin.")
            return
        
        cevap = self.txt_cevap.toPlainText().strip()
        if not cevap:
            QMessageBox.warning(self, "Hata", "Lütfen cevap yazın.")
            return
        
        ok, msg = self.sistem.sikayet_cevapla(self.current_sikayet_id, cevap)
        if ok:
            QMessageBox.information(self, "Başarılı", msg)
            self.refresh()
        else:
            QMessageBox.warning(self, "Hata", msg)

# ══════════════════════════════════════════════════════════
#  ANA PENCERE
# ══════════════════════════════════════════════════════════
class MainWindow(QMainWindow):
    def __init__(self, sistem: CarSharingSystem):
        super().__init__()
        self.setWindowTitle("Araç Paylaşım Yönetim Sistemi")
        self.setMinimumSize(1100, 700); self.resize(1200, 750)
        self.sistem = sistem
        self._build_ui()

    def _build_ui(self):
        merkez = QWidget(); merkez.setStyleSheet(f"background:{C['bg']};"); self.setCentralWidget(merkez)
        ana = QHBoxLayout(merkez); ana.setContentsMargins(0, 0, 0, 0); ana.setSpacing(0)

        sidebar = QFrame(); sidebar.setFixedWidth(280); sidebar.setStyleSheet(f"background:{C['sidebar']};border-radius:0 20px 20px 0;")
        sb = QVBoxLayout(sidebar); sb.setContentsMargins(0, 40, 0, 30); sb.setSpacing(15)
        
        # Modern başlık bölümü
        header_frame = QFrame(); header_frame.setStyleSheet("background:rgba(255,255,255,0.05);border-radius:15px;margin:0 15px;")
        header_lay = QVBoxLayout(header_frame); header_lay.setContentsMargins(20, 20, 20, 20); header_lay.setSpacing(5)
        
        l_icon = QLabel("🚗"); l_icon.setStyleSheet("color:white;font-size:32px;text-align:center;")
        l_icon.setAlignment(Qt.AlignCenter)
        l_tit = QLabel("Araç Paylaşım"); l_tit.setStyleSheet("color:white;font-size:18px;font-weight:700;font-family:'Segoe UI Semibold';text-align:center;")
        l_tit.setAlignment(Qt.AlignCenter)
        l_sub = QLabel("Yönetici Paneli"); l_sub.setStyleSheet("color:#A0AEC0;font-size:11px;text-align:center;font-family:'Segoe UI';")
        l_sub.setAlignment(Qt.AlignCenter)
        
        header_lay.addWidget(l_icon); header_lay.addWidget(l_tit); header_lay.addWidget(l_sub)
        sb.addWidget(header_frame)
        
        # Navigasyon butonları
        nav_frame = QFrame(); nav_frame.setStyleSheet("background:transparent;")
        nav_lay = QVBoxLayout(nav_frame); nav_lay.setContentsMargins(0, 20, 0, 0); nav_lay.setSpacing(5)
        
        self.nav = []
        for metin in ["📊 Dashboard", "🚗 Araçlar", "👤 Kullanıcılar", "🔑 Kiralamalar", "💬 Şikayetler"]:
            btn = SideBtn(metin); btn.clicked.connect(lambda _, m=metin: self._goto(m)); nav_lay.addWidget(btn); self.nav.append(btn)
        nav_lay.addStretch()
        sb.addWidget(nav_frame)
        ana.addWidget(sidebar)

        icerik = QWidget(); il = QVBoxLayout(icerik); il.setContentsMargins(0,0,0,0); il.setSpacing(0)
        topbar = QFrame(); topbar.setFixedHeight(70); topbar.setStyleSheet(f"background:{C['card']};border-bottom:1px solid {C['border']};border-radius:0 0 20px 20px;"); shadow(topbar)
        tl = QHBoxLayout(topbar); tl.setContentsMargins(40, 0, 40, 0)
        self.lbl_page = QLabel("Dashboard"); self.lbl_page.setStyleSheet(f"color:{C['accent']};font-size:18px;font-weight:700;font-family:'Segoe UI Semibold';")
        tl.addWidget(self.lbl_page); tl.addStretch()
        
        # Kullanıcı bilgisi kartı
        user_frame = QFrame(); user_frame.setStyleSheet(f"background:{C['row_alt']};border:1px solid {C['border']};border-radius:12px;padding:8px 16px;")
        user_lay = QHBoxLayout(user_frame); user_lay.setContentsMargins(8, 4, 16, 4); user_lay.setSpacing(8)
        user_icon = QLabel("👤"); user_icon.setStyleSheet(f"color:{C['accent']};font-size:16px;")
        user_name = QLabel("Berfin Karatoprak"); user_name.setStyleSheet(f"color:{C['text']};font-size:13px;font-weight:600;font-family:'Segoe UI Semibold';")
        user_lay.addWidget(user_icon); user_lay.addWidget(user_name)
        tl.addWidget(user_frame)
        
        il.addWidget(topbar)

        self.stack = QStackedWidget()
        self.p_dash = DashboardPage(self.sistem)
        self.p_arac = AracPage(self.sistem, self.p_dash)
        self.p_kul = KullaniciPage(self.sistem)
        self.p_kira = KiralamaPage(self.sistem, self.p_dash, self.p_arac)
        self.p_sika = ShikayetPage(self.sistem)

        self.stack.addWidget(self.p_dash); self.stack.addWidget(self.p_arac)
        self.stack.addWidget(self.p_kul); self.stack.addWidget(self.p_kira); self.stack.addWidget(self.p_sika)
        il.addWidget(self.stack); ana.addWidget(icerik)
        self._goto("📊 Dashboard")

    def _goto(self, sayfa):
        idx = {"📊 Dashboard": 0, "🚗 Araçlar": 1, "👤 Kullanıcılar": 2, "🔑 Kiralamalar": 3, "💬 Şikayetler": 4}[sayfa]
        self.stack.setCurrentIndex(idx); self.lbl_page.setText(sayfa[2:])
        for i, b in enumerate(self.nav): b.setChecked(i == idx)
        if idx == 0: self.p_dash.refresh()
        if idx == 1: self.p_arac.refresh()
        if idx == 2: self.p_kul.refresh()
        if idx == 3: self.p_kira.refresh()
        if idx == 4: self.p_sika.refresh()

class UserWindow(QMainWindow):
    def __init__(self, sistem: CarSharingSystem, kullanici: Kullanici):
        super().__init__()
        self.sistem = sistem
        self.kullanici = kullanici
        self.setWindowTitle("Araç Paylaşım - Kullanıcı Paneli")
        self.setMinimumSize(1100, 650); self.resize(1200, 750)
        self._build_ui()

    def _build_ui(self):
        merkez = QWidget(); merkez.setStyleSheet(f"background:{C['bg']};"); self.setCentralWidget(merkez)
        ana = QHBoxLayout(merkez); ana.setContentsMargins(0, 0, 0, 0); ana.setSpacing(0)

        # Sidebar
        sidebar = QFrame(); sidebar.setFixedWidth(220); sidebar.setStyleSheet(f"background:{C['sidebar']};border-radius:0 20px 20px 0;")
        sb = QVBoxLayout(sidebar); sb.setContentsMargins(0, 30, 0, 30); sb.setSpacing(15)
        
        # Modern başlık
        header_frame = QFrame(); header_frame.setStyleSheet("background:rgba(255,255,255,0.05);border-radius:12px;margin:0 12px;")
        header_lay = QVBoxLayout(header_frame); header_lay.setContentsMargins(15, 15, 15, 15); header_lay.setSpacing(5)
        
        menu_icon = QLabel("📱"); menu_icon.setStyleSheet("color:white;font-size:24px;text-align:center;")
        menu_icon.setAlignment(Qt.AlignCenter)
        lbl = QLabel("Kullanıcı\nPaneli"); lbl.setStyleSheet("color:white;font-size:16px;font-weight:700;font-family:'Segoe UI Semibold';text-align:center;")
        lbl.setAlignment(Qt.AlignCenter)
        
        header_lay.addWidget(menu_icon); header_lay.addWidget(lbl)
        sb.addWidget(header_frame)
        
        # Navigasyon butonları
        nav_frame = QFrame(); nav_frame.setStyleSheet("background:transparent;")
        nav_lay = QVBoxLayout(nav_frame); nav_lay.setContentsMargins(0, 20, 0, 0); nav_lay.setSpacing(8)
        
        self.nav_btns = []
        for metin in ["🚗 Araçlar", "💬 Şikayet Gönder"]:
            btn = SideBtn(metin); btn.clicked.connect(lambda _, m=metin: self._goto_page(m)); nav_lay.addWidget(btn); self.nav_btns.append(btn)
        nav_lay.addStretch()
        sb.addWidget(nav_frame)
        ana.addWidget(sidebar)

        # İçerik
        icerik = QWidget(); il = QVBoxLayout(icerik); il.setContentsMargins(0, 0, 0, 0); il.setSpacing(0)
        
        top = QFrame(); top.setFixedHeight(70); top.setStyleSheet(f"background:{C['card']};border-bottom:1px solid {C['border']};border-radius:0 0 20px 20px;"); shadow(top); tlay = QHBoxLayout(top)
        tlay.setContentsMargins(40, 0, 40, 0)
        
        # Kullanıcı hoşgeldiniz kartı
        welcome_frame = QFrame(); welcome_frame.setStyleSheet(f"background:{C['row_alt']};border:1px solid {C['border']};border-radius:12px;padding:8px 16px;")
        welcome_lay = QHBoxLayout(welcome_frame); welcome_lay.setContentsMargins(8, 4, 16, 4); welcome_lay.setSpacing(8)
        welcome_icon = QLabel("👋"); welcome_icon.setStyleSheet(f"color:{C['accent']};font-size:16px;")
        self.lbl_welcome = QLabel(f"Hoşgeldiniz, {self.kullanici.ad}"); self.lbl_welcome.setStyleSheet(f"color:{C['text']};font-size:14px;font-weight:600;font-family:'Segoe UI Semibold';")
        welcome_lay.addWidget(welcome_icon); welcome_lay.addWidget(self.lbl_welcome)
        tlay.addWidget(welcome_frame); tlay.addStretch()
        
        # Çıkış butonu kartı
        logout_frame = QFrame(); logout_frame.setStyleSheet(f"background:{C['row_alt']};border:1px solid {C['border']};border-radius:12px;padding:8px 16px;")
        logout_lay = QHBoxLayout(logout_frame); logout_lay.setContentsMargins(8, 4, 16, 4); logout_lay.setSpacing(8)
        logout_icon = QLabel("🚪"); logout_icon.setStyleSheet(f"color:{C['danger']};font-size:16px;")
        btn_logout = QPushButton("Çıkış"); btn_logout.setStyleSheet(f"QPushButton{{background:transparent;border:none;color:{C['danger']};font-size:13px;font-weight:600;font-family:'Segoe UI Semibold';}} QPushButton:hover{{color:#e53e3e;}}")
        btn_logout.clicked.connect(self.close)
        logout_lay.addWidget(logout_icon); logout_lay.addWidget(btn_logout)
        tlay.addWidget(logout_frame)
        
        il.addWidget(top)

        # Stack
        self.stack = QStackedWidget()
        self.p_araclar = UserAraclarPage(self.sistem, self.kullanici)
        self.p_sikayet = UserShikayetPage(self.sistem, self.kullanici)
        self.stack.addWidget(self.p_araclar); self.stack.addWidget(self.p_sikayet)
        il.addWidget(self.stack)
        
        ana.addWidget(icerik)
        self._goto_page("🚗 Araçlar")

    def _goto_page(self, sayfa):
        idx = {"🚗 Araçlar": 0, "💬 Şikayet Gönder": 1}[sayfa]
        self.stack.setCurrentIndex(idx)
        for i, b in enumerate(self.nav_btns): b.setChecked(i == idx)
        if idx == 0: self.p_araclar.refresh()
        if idx == 1: self.p_sikayet.refresh()

class UserAraclarPage(QWidget):
    def __init__(self, sistem: CarSharingSystem, kullanici: Kullanici):
        super().__init__(); self.sistem = sistem; self.kullanici = kullanici; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        
        lbl = QLabel("Müsait Araçlar"); lbl.setStyleSheet(f"color:{C['text']};font-size:22px;font-weight:bold;font-family:'Segoe UI Semibold';")
        lay.addWidget(lbl)

        self.tablo = QTableWidget(); self.tablo.setColumnCount(7)
        self.tablo.setHorizontalHeaderLabels(["Araç ID", "Marka", "Model", "Kilometre", "Durum", "TOPLAM TUTAR", "Saatlik Ücret"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tablo.verticalHeader().setVisible(False)
        self.tablo.setStyleSheet(TABLE_SS)
        lay.addWidget(self.tablo)

        buton_satir = QHBoxLayout(); buton_satir.addStretch()
        self.btn_kirala = QPushButton("Seçili Aracı Kirala")
        self.btn_kirala.setStyleSheet(btn_success_ss()); self.btn_kirala.clicked.connect(self._kirala)
        buton_satir.addWidget(self.btn_kirala)
        lay.addLayout(buton_satir)

        self.timer = QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(60000)
        self.refresh()

    def refresh(self):
        self.tablo.setRowCount(0)
        for a in self.sistem.get_tum_araclar():
            r = self.tablo.rowCount(); self.tablo.insertRow(r)
            self.tablo.setItem(r, 0, QTableWidgetItem(str(a.arac_id)))
            self.tablo.setItem(r, 1, QTableWidgetItem(a.marka)); self.tablo.setItem(r, 2, QTableWidgetItem(a.model))
            self.tablo.setItem(r, 3, QTableWidgetItem(f"{a.kilometre} km"))
            
            # Modern badge-style durum göstergesi
            durum_text = "● Müsait" if a.musait_mi else "● Kirada"
            durum_color = C['badge_success'] if a.musait_mi else C['badge_danger']
            durum = QTableWidgetItem(durum_text)
            durum.setForeground(QColor(durum_color))
            durum.setFont(QFont("Segoe UI Semibold", 10))
            self.tablo.setItem(r, 4, durum)

            if a.musait_mi:
                toplam_text = "0.00 ₺"
            else:
                baslangic = self.sistem.get_aktif_kiralama_by_arac(a.arac_id)
                if baslangic:
                    try:
                        start = datetime.strptime(baslangic, "%Y-%m-%d %H:%M:%S")
                        saat_farki = (datetime.now() - start).total_seconds() / 3600
                        toplam = max(saat_farki, 0) * a.saatlik
                        toplam_text = f"{toplam:.2f} ₺"
                    except ValueError:
                        toplam_text = ""
                else:
                    toplam_text = ""

            self.tablo.setItem(r, 5, QTableWidgetItem(toplam_text))
            self.tablo.setItem(r, 6, QTableWidgetItem(f"{a.saatlik:.2f} ₺"))

    def _kirala(self):
        row = self.tablo.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Uyarı", "Lütfen kiralamak için bir araç seçin.")
            return
        arac_id = int(self.tablo.item(row, 0).text())
        if self.tablo.item(row, 4).text() != "Müsait":
            QMessageBox.warning(self, "Uyarı", "Seçili araç şu anda kirada.")
            return
        ok, msg = self.sistem.kiralama_yap(arac_id, self.kullanici.kullanici_id)
        QMessageBox.information(self, "Kiralama", msg)
        if ok:
            self.refresh()

class UserShikayetPage(QWidget):
    def __init__(self, sistem: CarSharingSystem, kullanici: Kullanici):
        super().__init__(); self.sistem = sistem; self.kullanici = kullanici; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        
        lbl = QLabel("Şikayet Gönder"); lbl.setStyleSheet(f"color:{C['text']};font-size:22px;font-weight:bold;font-family:'Segoe UI Semibold';")
        lay.addWidget(lbl)

        # Form
        form_frame = QFrame(); form_frame.setStyleSheet(card_ss()); shadow(form_frame); form_lay = QVBoxLayout(form_frame)
        form_lay.setContentsMargins(25, 25, 25, 25); form_lay.setSpacing(15)

        # Araç seçimi
        arac_lay = QHBoxLayout()
        arac_lay.addWidget(QLabel("Araç Seçin:"))
        self.cmb_arac = QComboBox(); self.cmb_arac.setStyleSheet(input_ss())
        for a in self.sistem.get_tum_araclar():
            self.cmb_arac.addItem(f"{a.marka} {a.model}", a.arac_id)
        arac_lay.addWidget(self.cmb_arac); arac_lay.addStretch()
        form_lay.addLayout(arac_lay)

        # Başlık
        form_lay.addWidget(QLabel("Şikayet Başlığı:"))
        self.inp_baslik = QLineEdit(); self.inp_baslik.setPlaceholderText("Kısa başlık yazın...")
        self.inp_baslik.setStyleSheet(input_ss()); form_lay.addWidget(self.inp_baslik)

        # İçerik
        form_lay.addWidget(QLabel("Şikayet İçeriği:"))
        self.txt_icerik = QTextEdit(); self.txt_icerik.setPlaceholderText("Şikayetinizi detaylı bir şekilde yazın...")
        self.txt_icerik.setMinimumHeight(150)
        self.txt_icerik.setStyleSheet(f"QTextEdit{{background:{C['input_bg']};border:1px solid {C['border']};border-radius:8px;padding:10px;}}")
        form_lay.addWidget(self.txt_icerik)

        # Butonlar
        btn_lay = QHBoxLayout(); btn_lay.addStretch()
        btn_gonder = QPushButton("✓ Şikayet Gönder")
        btn_gonder.setStyleSheet(btn_success_ss()); btn_gonder.clicked.connect(self._gonder)
        btn_temizle = QPushButton("🔄 Temizle")
        btn_temizle.setStyleSheet(f"QPushButton{{background:{C['text_sub']};color:#fff;border:none;border-radius:8px;padding:9px 18px;font-weight:bold;}} QPushButton:hover{{background:{C['text']};}}")
        btn_temizle.clicked.connect(self._temizle)
        btn_lay.addWidget(btn_gonder); btn_lay.addWidget(btn_temizle)
        form_lay.addLayout(btn_lay)

        lay.addWidget(form_frame); lay.addStretch()

    def refresh(self):
        pass

    def _gonder(self):
        if not self.inp_baslik.text().strip():
            QMessageBox.warning(self, "Hata", "Lütfen bir başlık yazın.")
            return
        if not self.txt_icerik.toPlainText().strip():
            QMessageBox.warning(self, "Hata", "Lütfen şikayet içeriğini yazın.")
            return

        arac_id = self.cmb_arac.currentData()
        ok, msg = self.sistem.sikayet_ekle(arac_id, self.kullanici.kullanici_id, self.inp_baslik.text(), self.txt_icerik.toPlainText())
        if ok:
            QMessageBox.information(self, "Başarılı", msg)
            self._temizle()
        else:
            QMessageBox.warning(self, "Hata", msg)

    def _temizle(self):
        self.inp_baslik.clear(); self.txt_icerik.clear()


def main():
    app = QApplication(sys.argv); app.setStyle("Fusion"); QApplication.setFont(QFont("Segoe UI Semibold", 10))
    p = QPalette(); p.setColor(QPalette.Window, QColor(C['bg'])); p.setColor(QPalette.WindowText, QColor(C['text'])); p.setColor(QPalette.Base, QColor(C['card'])); p.setColor(QPalette.AlternateBase, QColor(C['row_alt'])); p.setColor(QPalette.Text, QColor(C['text'])); p.setColor(QPalette.Button, QColor(C['card'])); p.setColor(QPalette.ButtonText, QColor(C['text'])); p.setColor(QPalette.Highlight, QColor(C['accent']))
    app.setPalette(p)

    sistem = CarSharingSystem()
    if not sistem.get_tum_araclar():
        sistem.arac_ekle(Arac(1, "Renault", "Clio", 45000, True, 250.0, 40.0))
        sistem.arac_ekle(Arac(2, "Fiat", "Egea", 32000, True, 230.0, 35.0))
    if not sistem.get_tum_kullanicilar():
        sistem.kullanici_ekle(Kullanici(1, "Berfin Karatoprak", "EH123456"))
        sistem.kullanici_ekle(Kullanici(2, "Merve Yılmaz", "EH987654"))

    login = LoginWindow(sistem)
    if login.exec_() == QDialog.Accepted:
        if login.is_admin:
            win = MainWindow(sistem)
        else:
            win = UserWindow(sistem, login.kullanici)
        win.show(); sys.exit(app.exec_())

if __name__ == "__main__":
    main()