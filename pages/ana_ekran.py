import sys
import hashlib
from datetime import datetime, timedelta
from PyQt5 import uic, QtWidgets, QtCore, QtGui
from PyQt5.QtCore import pyqtSignal, Qt, QDate, QTime, QDateTime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QMessageBox, QTableWidgetItem, QFileDialog, QCompleter, QHeaderView, QSizePolicy, QShortcut,
    QAbstractItemView
)
from PyQt5.QtGui import QPixmap, QColor, QKeySequence

from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as  FigureCanvas

import numpy as np
from pathlib import Path
import shutil
import uuid

from pymongo.errors import PyMongoError

from services.database import Database

sshFile = Path(__file__).resolve().parent.parent / "style.qss"

UI_DIR = Path(__file__).resolve().parent.parent / "ui"
BASE_DIR = Path(__file__).resolve().parent.parent
IMAGES_DIR = BASE_DIR / "images"


print(UI_DIR)

def completer_yap(cmb, placeholder="Ara veya seç..."):
    completer = cmb.completer()
    completer.setFilterMode(Qt.MatchContains)
    completer.setCaseSensitivity(Qt.CaseInsensitive)
    completer.setCompletionMode(QCompleter.PopupCompletion)
    cmb.setCurrentIndex(-1)
    cmb.lineEdit().setPlaceholderText(placeholder)



def kare_yap(yol, kenar):
    pm = QtGui.QPixmap(yol)
    if pm.isNull():
        return pm
    pm = pm.scaled(kenar, kenar, QtCore.Qt.KeepAspectRatioByExpanding
                               , QtCore.Qt.SmoothTransformation)
    x = (pm.width() - kenar) // 2
    y = (pm.height() - kenar) // 2
    return pm.copy(x, y, kenar, kenar)


class Ekran(QMainWindow):
    SUTUN = 5
    BOSLUK = 10
    CUBUK_PAYI = 20

    def __init__(self, kullanici_id): #, kullanici_id
        super().__init__()
        title = "Arch for Art"
        self.setWindowTitle(title)
        uic.loadUi(UI_DIR / "ekran.ui", self)
        self.liste = self.listEser
        self.db    = Database()
        self.ekle  = EkleWidget()
        self.sergi = SergiOlustur()
        self.musteri = MusteriOlustur()
        self.sanatci = SanatciOlustur()
        self.ziyaretci = ZiyaretciOlustur()
        self.eser_odak = None
        self.listeWidth = 0
        kullanici_ismi = self.db.kullanici_id_ara(kullanici_id)["kullanici_adi"]
        self.lblOturum.setText("@"+kullanici_ismi)

        self.ekle.veri_gonderildi.connect(self.eser_kaydet)
        self.sergi.veri_gonderildi.connect(self.sergi_olustur)
        self.sanatci.veri_gonderildi.connect(self.sanatci_olustur)
        self.musteri.veri_gonderildi.connect(self.musteri_olustur)
        self.ziyaretci.veri_gonderildi.connect(self.ziyaret_olustur)


        with open(sshFile, "r") as fh:
            self.setStyleSheet(fh.read())

        self.tablo_stretch(self.tablo, self.tablo2, self.tablo3, self.tablo4, self.tablo5, self.tablo6)

        # Listeleme butonları:
        self.secili_liste = None # en son hangisi seçilmişse bir veri değişikliğinde onu tekrar çağırayım ki hazır olarak güncellenmiş hali gözüksün.
        self.btnEserler.clicked.connect(lambda: self.display(0))
        self.btnSatilanEserler.clicked.connect(lambda: self.display(1))
        self.btnZiyaretciler.clicked.connect(lambda: self.display(2))
        self.btnSanatcilar.clicked.connect(lambda: self.display(3))
        self.btnMusteriler.clicked.connect(lambda: self.display(4))
        self.btnSergiler.clicked.connect(lambda: self.display(5))

        self.tabWidget.currentChanged.connect(lambda index: self.genislik_kontrol()) # index yutulsun.
        self.liste.itemClicked.connect(self.eser_secildi)
        self.btnEserEkle.clicked.connect(lambda: self.pencere_ac(self.ekle))
        self.btnSergiEkle.clicked.connect(lambda: self.pencere_ac(self.sergi))
        self.btnSanatciEkle.clicked.connect(lambda: self.pencere_ac(self.sanatci))
        self.btnMusteriEkle.clicked.connect(lambda: self.pencere_ac(self.musteri))
        self.btnZiyaretciEkle.clicked.connect(lambda: self.pencere_ac(self.ziyaretci))



        self.listEser.itemDoubleClicked.connect(self.cift_tiklandi)
        self.btnAra.clicked.connect(self.arama_yapildi)

        #self.btnPaketYukle.clicked.connect(self.eser_verisi_ekle)
        #self.btnPaketIndir.clicked.connect(self.eser_verisi_indir)


        self.listeyi_olustur(self.db.eserleri_getir())

        self.eserleri_yukle()
        self.sanatcilari_listeye_yukle()
        self.musterileri_listeye_yukle()
        self.sergileri_listeye_yukle()
        self.satilan_eserleri_yukle()
        self.ziyaretleri_listeye_yukle()

        self.display(0)
        self.sergileri_yukle(self.sergi)
        self.sergileri_yukle(self.ekle)
        self.sanatcilari_yukle(self.sanatci)
        self.sanatcilari_yukle(self.ekle)
        self.musterileri_yukle(self.musteri)
        self.ziyaretcileri_yukle()

        self.sergi_renk_paleti = {"[239, 41, 41]" : self.sergi.btnR1, "[252, 233, 79]" : self.sergi.btnR2, "[138, 226, 52]": self.sergi.btnR3,
                                  "[52, 226, 226]": self.sergi.btnR4, "[173, 127, 168]": self.sergi.btnR5, }
        
        self.sergi.cmbSergiler.currentTextChanged.connect(lambda text: self.sergi_bilgisi_yukle(text))
        self.sanatci.cmbSanatcilar.currentTextChanged.connect(lambda text: self.sanatci_bilgisi_yukle(text))
        self.musteri.cmbMusteriler.currentTextChanged.connect(lambda text: self.musteri_bilgisi_yukle(text))
                
        self.cmbFiltre.setCurrentText("Tümü")
        self.satis_grafik_yukle()
        self.ziyaret_grafik_yukle()

        QShortcut(QKeySequence(Qt.Key.Key_Delete), self.liste,  activated=self.eser_sil)
        QShortcut(QKeySequence(Qt.Key.Key_Delete), self.tablo,  activated=self.eser_sil)
        QShortcut(QKeySequence(Qt.Key.Key_Delete), self.tablo4, activated=self.sanatci_sil)
        QShortcut(QKeySequence(Qt.Key.Key_Delete), self.tablo5, activated=self.musteri_sil)
        QShortcut(QKeySequence(Qt.Key.Key_Delete), self.tablo6, activated=self.sergi_sil)

        QShortcut(QKeySequence("F11"), self, activated=self.tam_ekran)

    def tam_ekran(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()


    def secili_id(self, tablo):
        row = tablo.currentRow()
        if row < 0:
            return None
        item = tablo.item(row, 0)
        if item is None:
            return None
        return item.data(Qt.UserRole)


    def eser_sil(self):
        eser_id = self.secili_id(self.tablo)
        if eser_id is None:
            return
        if QMessageBox.question(self, "Sil", "Seçili eser silinsin mi?") == QMessageBox.Yes:
            self.resmi_klasorden_sil(eser_id)
            self.db.eser_sil(eser_id)
            self.listeyi_olustur(self.db.eserleri_getir())
            self.eserleri_yukle()
            self.sergileri_listeye_yukle()

    def sanatci_sil(self):
        sanatci_id = self.secili_id(self.tablo4)
        if sanatci_id is None:
            return
        if QMessageBox.question(self, "Sil", "Seçili sanatçı silinsin mi?") == QMessageBox.Yes:
            self.db.sanatci_sil(sanatci_id)
            self.sanatcilari_listeye_yukle()
            self.eserleri_yukle()

    
    def musteri_sil(self):
        musteri_id = self.secili_id(self.tablo5)
        if musteri_id is None:
            return
        if QMessageBox.question(self, "Sil", "Seçili müşteri silinsin mi?") == QMessageBox.Yes:
            self.db.musteri_sil(musteri_id)
            self.musterileri_listeye_yukle()
            self.eserleri_yukle()

    def sergi_sil(self):
        sergi_id = self.secili_id(self.tablo6)
        if sergi_id is None:
            return
        if QMessageBox.question(self, "Sil", "Seçili sergi silinsin mi?") == QMessageBox.Yes:
            self.db.sergi_sil(sergi_id)
            self.sergileri_listeye_yukle()
            self.listeyi_olustur(self.db.eserleri_getir())
            self.eserleri_yukle()



    #liste display
    def display(self, i):
        self.stack.setCurrentIndex(i)

    def tablo_stretch(self, *tablolar):
        for tablo in tablolar:
            tablo.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            tablo.verticalHeader().setVisible(False)
            tablo.setSelectionBehavior(QAbstractItemView.SelectRows)


    def resmi_klasorden_sil(self, eser_id):
        try:
            eser = self.db.eser_bul(eser_id)
            resim_yolu = Path(eser["yol"]).resolve()
            resim_yolu.unlink()
            return True
        except PermissionError:
            return False


    def sergi_bilgisi_yukle(self, text):
        self.sergi.txtSergiAd.clear()
        self.sergi.btnR1.setChecked(True)
        self.sergi.dateBaslangic.setDate(QDate.currentDate())
        self.sergi.dateBitis.setDate(QDate.currentDate())

        if text != "Yeni Sergi" and text != self.sergi.txtSergiAd.text():
            sergi = self.db.sergi_ara(text)
            if sergi is not None:
                self.sergi.txtSergiAd.setText(sergi["sergi_ismi"])
                btn = self.sergi_renk_paleti[f"{sergi["renk"]}"]
                btn.setChecked(True)
                self.sergi.dateBaslangic.setDate(QDate.fromString(sergi["baslangic_tarihi"], "dd-MM-yy"))
                self.sergi.dateBitis.setDate(QDate.fromString(sergi["bitis_tarihi"], "dd-MM-yy"))


    def sanatci_bilgisi_yukle(self, text):
        self.sanatci.txtSanatciAdi.clear()
        self.sanatci.txtTelefon.clear()
        self.sanatci.txtEmail.clear()
        self.sanatci.txtKomisyonOrani.clear()

        # Yeni sanatçı oluştuğunda cmbSanatcilar onu seçili hale getiriyor ve bu metot tetikleniyor, hala veritabanına kaydedilmediği için onun ismini 
        # de koşula eklemeliyiz.
        if text != "Yeni Sanatçı" and text != self.sanatci.txtSanatciAdi.text():
            sanatci = self.db.sanatci_ara(text)
            if sanatci is not None:
                self.sanatci.txtSanatciAdi.setText(sanatci["sanatci_ismi"])
                self.sanatci.txtTelefon.setText(sanatci["sanatci_telefon"])
                self.sanatci.txtEmail.setText(sanatci["sanatci_email"])
                self.sanatci.txtKomisyonOrani.setText(sanatci["komisyon_orani"])

   


    def musteri_bilgisi_yukle(self, text):
        self.musteri.txtMusteriAdi.clear()
        self.musteri.txtTelefon.clear()
        self.musteri.txtEmail.clear()

        if text != "Yeni Müşteri" and text != self.musteri.txtMusteriAdi.text():
            musteri = self.db.musteri_ara(text)
            if musteri is not None:
                self.musteri.txtMusteriAdi.setText(musteri["musteri_ismi"])
                self.musteri.txtTelefon.setText(musteri["musteri_telefon"])
                self.musteri.txtEmail.setText(musteri["musteri_email"])


        

    def ziyaretcileri_yukle(self):
        current_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        self.ziyaretci.txtTarih.setText(current_time.strftime("%Y.%m.%d"))
        ziyaret = self.db.ziyaret_ara(current_time)
        ziyaret_sayisi = ziyaret["ziyaretci_sayisi"] if ziyaret else 0
        self.ziyaretci.txtZiyaret.setText(str(ziyaret_sayisi))


    def ziyaret_olustur(self, ziyaret_sayisi):
        current_time     = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        ziyaret = self.db.ziyaret_ara(current_time)
        if ziyaret is None:
            ziyaret = {
            "ziyaretci_sayisi":ziyaret_sayisi,
            "tarih":current_time
            }
            self.db.ziyaretci_ekle(ziyaret)
        else: self.db.ziyaret_guncelle(current_time, ziyaret_sayisi)

        self.ziyaretcileri_yukle()
        self.ziyaretleri_listeye_yukle()
        self.ziyaret_grafik_guncelle()

    def sanatci_olustur(self, id, isim, telefon, email, komisyon_orani):
        degerler = {
            "sanatci_ismi"    : isim,
            "sanatci_telefon" : telefon,
            "sanatci_email"   : email,
            "komisyon_orani"  : komisyon_orani
        }
        print(id is None)
        if id is None:
            self.db.sanatci_ekle(degerler)
        else:
            self.db.sanatci_guncelle(id, degerler)

        self.sanatcilari_yukle(self.sanatci)
        self.sanatcilari_yukle(self.ekle)
        self.sanatcilari_listeye_yukle()

        self.sanatci.hide()


    def satis_grafik_verisi(self):
        veri = self.db.son_15_gun_satis()
        gunler = [(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                   for i in range(14, -1, -1)]
        etiketler = [g[5:] for g in gunler]
        degerler = [veri.get(g, 0) for g in gunler]
        return etiketler, degerler


    def satis_grafik_yukle(self):
        self.canvas = Canvas()
        self.grafikSatis.layout().addWidget(self.canvas)
        self.satis_grafik_guncelle()


    
    def satis_grafik_guncelle(self):
        etiketler, degerler = self.satis_grafik_verisi()
        self.canvas.ciz(etiketler, degerler)


    def ziyaret_grafik_verisi(self):
        veri = self.db.son_15_gun_ziyaret()
        gunler = [(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                  for i in range(14, -1, -1)]
        etiketler = [g[5:] for g in gunler]
        degerler = [veri.get(g, 0) for g in gunler]
        print("SON_15_GUN_VERI:", veri)
        print("DEGERLER:", degerler)
        return etiketler, degerler
    
    def ziyaret_grafik_yukle(self):
        self.canvas2 = Canvas2()
        self.grafikZiyaret.layout().addWidget(self.canvas2)
        self.ziyaret_grafik_guncelle()


    def ziyaret_grafik_guncelle(self):
        etiketler, degerler = self.ziyaret_grafik_verisi()
        self.canvas2.ciz(etiketler, degerler)




    def sanatcilari_yukle(self, w):
        w.cmbSanatcilar.clear()
        if w != self.ekle and w != self.eser_odak: w.cmbSanatcilar.addItem("Yeni Sanatçı", None)
        if w == self.eser_odak: w.cmbSanatcilar.addItem("", None)
        sanatcilar = list(self.db.sanatcilari_getir())
        for sanatci in sanatcilar:
            w.cmbSanatcilar.addItem(sanatci["sanatci_ismi"], sanatci["_id"])


    def musteri_olustur(self, id, isim, telefon, email):
        degerler = {
            "musteri_ismi"     : isim,
            "musteri_telefon"  : telefon,
            "musteri_email"    : email
            
        }
        print(degerler)
        print(id is None)
        # Eğer müşteri seçilmemişse cmbMusteriler'de id'si None olan "Yeni Müşteri" item'ı seçilidir. 
        if id is None:
            self.db.musteri_ekle(degerler)
        else:
            self.db.musteri_guncelle(id, degerler)


        self.musterileri_yukle(self.musteri)
        self.musterileri_listeye_yukle()

        self.musteri.hide()
    #degerlerin öncesine $set eklenmeli mi?
    #cmbboxtaki müşterilerin UserRole'ünü idsini ayarla.

    def musterileri_yukle(self, w):
        w.cmbMusteriler.clear()
        if w != self.ekle and w != self.eser_odak: w.cmbMusteriler.addItem("Yeni Müşteri", None)
        if w == self.eser_odak: w.cmbMusteriler.addItem("", None)
        musteriler = list(self.db.musterileri_getir())
        for musteri in musteriler:
            w.cmbMusteriler.addItem(musteri["musteri_ismi"], musteri["_id"])



    def sergileri_yukle(self, w):
        w.cmbSergiler.clear()
        if w != self.ekle and w != self.eser_odak: w.cmbSergiler.addItem("Yeni Sergi", None)
        if w == self.eser_odak: w.cmbSergiler.addItem("", None)
        sergiler = list(self.db.sergileri_getir())

        for sergi in sergiler:
            w.cmbSergiler.addItem(sergi["sergi_ismi"], sergi["_id"])


    def sergi_olustur(self, id, sergi_ad, renk, baslangic_tarihi, bitis_tarihi):
        degerler = {
            "sergi_ismi" : sergi_ad,
            "renk"       : renk,
            "baslangic_tarihi" : baslangic_tarihi,
            "bitis_tarihi" : bitis_tarihi,
        } 

        if sergi_ad == "":
            QMessageBox.warning(self, "Hata", "Serginin ismini giriniz.")
            return

        # tarih kontrolü

        if id is None:
            self.db.sergi_ekle(degerler)
        else:
            self.db.sergi_guncelle(id, degerler)

        self.sergileri_yukle(self.ekle)
        self.sergileri_yukle(self.sergi)
        self.sergileri_listeye_yukle()
        self.listeyi_olustur(self.db.eserleri_getir())
        self.sergi.hide()
        

    def arama_yapildi(self):
        sorgu = self.txtAra.text()
        secim = self.cmbFiltre.currentText()
        self.listeyi_olustur(self.db.eser_ara(sorgu, secim))



    def eser_kaydet(self, yol, eser_ismi, tur, yil, sanatci, sergi, durum, fiyat, komisyon_orani, aciklama):
        eser = {
            "yol"      : yol,
            "eser_ismi": eser_ismi,
            "tur"      : tur,
            "yil"      : yil,
            "sanatci"  : sanatci,
            "sergi"    : sergi,
            "durum"    : durum,
            "fiyat"    : fiyat,
            "komisyon_orani" : komisyon_orani,
            "aciklama" : aciklama,
            "musteri"  : None
        }
        self.db.eser_ekle(eser)
        self.listeye_ekle(eser)
        self.eserleri_yukle()
        self.sergileri_listeye_yukle()   


    def cift_tiklandi(self, item):
        eser_id = item.data(Qt.UserRole)
        eser = self.db.eser_bul(eser_id)
        sergi_id = eser["sergi"]
        self.eser_odak = EserOdak(eser)
   

        self.hizala(self.eser_odak)
        self.sergileri_yukle(self.eser_odak)
        self.sanatcilari_yukle(self.eser_odak)
        self.musterileri_yukle(self.eser_odak)
        self.eser_odak.btnMusteri.clicked.connect(lambda: self.musteri_islem(eser_id))
        self.eser_odak.btnKaydet.clicked.connect(lambda: self.kaydet(eser_id, sergi_id))
        self.eser_odak.cmbDurum.currentTextChanged.connect(lambda secim: self.durum_degisti(eser_id, secim))
        self.eser_odak.cmbSanatcilar.currentTextChanged.connect(self.sanatci_kaldirildi_mi)
        self.eser_odak.txtFiyat.setEnabled(False)
        self.eser_odak.txtKomisyonOrani.setEnabled(False)

        if eser["durum"] == "Satışta": self.eser_odak.btnMusteri.setText("Rezerve Et")
        if eser["durum"] == "Rezerve": self.eser_odak.btnMusteri.setText("Sat")

        sanatci = self.db.sanatci_ara(eser["sanatci"])
        sergi = self.db.sergi_ara(eser["sergi"])
        musteri = self.db.musteri_ara(eser["musteri"])

        if sanatci is not None: sanatci = sanatci["sanatci_ismi"] 
        else: sanatci = ""
        if sergi is not None: sergi = sergi["sergi_ismi"]
        else: sergi = ""
        if musteri is not None: musteri = musteri["musteri_ismi"]
        else: musteri = ""
        fiyat = str(eser["fiyat"])
        komisyon = str(eser["komisyon_orani"])


        for i in (sanatci, sergi, fiyat, komisyon, musteri):
            if i is None: i = ""

        self.eser_odak.txtEserIsmi.setText(str(eser["eser_ismi"]))
        self.eser_odak.txtTur.setText(str(eser["tur"]))
        self.eser_odak.txtYil.setText(eser["yil"])
        self.eser_odak.cmbSanatcilar.setCurrentText(sanatci)
        self.eser_odak.cmbSergiler.setCurrentText(sergi)
        self.eser_odak.cmbDurum.setCurrentText(str(eser["durum"]))
        self.eser_odak.txtFiyat.setText(str(fiyat))
        self.eser_odak.txtKomisyonOrani.setText(str(komisyon))
        self.eser_odak.cmbMusteriler.setCurrentText(musteri)
        self.eser_odak.txtAciklama.setPlainText(str(eser["aciklama"]))
        self.eser_odak.cmbDurum.setCurrentText(str(eser["durum"]))


        if eser["fiyat"] == "": self.eser_odak.txtFiyat_2.setText("--")   
        else: self.eser_odak.txtFiyat_2.setText(eser["fiyat"])


        if eser["komisyon_orani"] == "": self.eser_odak.txtKomisyonOrani_2.setText("--")   
        else: self.eser_odak.txtKomisyonOrani_2.setText(eser["komisyon_orani"])

        self.eser_odak.show()

    def sanatci_kaldirildi_mi(self):
        if self.eser_odak.cmbSanatcilar.currentText() == "":
            self.eser_odak.txtKomisyonOrani.clear()

    def durum_degisti(self, eser_id, secim):
        eser = self.db.eser_bul(eser_id)
        if secim == "Satışta":
            durum = True
            # eser fiyatı 0TL olsun ve komisyon 0 olsun ve veritabanına yazdırılsın.
            # eğer rezerve durumundan satışta'ya geçildiyse var olan fiyat ve komisyon korunsun,
            if eser["durum"] == "Rezerve":
                pass
            if eser["durum"] == "Satılık değil":
                self.db.varsayilan_eser_fiyat_komisyon(eser_id)
                self.eser_odak.txtFiyat.setText("0")
                self.eser_odak.txtKomisyonOrani.setText("0")
                self.eser_odak.txtKomisyonOrani_2.setText("0")
                self.eser_odak.txtFiyat_2.setText("0")

            self.db.musteri_iptal(eser_id)
            self.db.eser_rezerve_iptal(eser_id, "Satışta")
        elif secim == "Satılık değil":
            durum = False
            self.eser_odak.txtFiyat.clear()
            self.eser_odak.txtKomisyonOrani.clear()
            self.eser_odak.txtKomisyonOrani_2.setText("--")
            self.eser_odak.txtFiyat_2.setText("--")
            self.db.eser_fiyat_iptal(eser_id)
            self.db.eser_komisyon_iptal(eser_id)
            self.db.musteri_iptal(eser_id)
            self.db.eser_rezerve_iptal(eser_id, "Satılık değil")
            self.eser_odak.btnMusteri.setText("Rezerve et")
        elif secim == "Rezerve": 
            durum = False
            self.eser_odak.cmbDurum.setCurrentText("Rezerve")
        self.eser_odak.txtFiyat.setEnabled(durum)
        self.eser_odak.txtKomisyonOrani.setEnabled(durum)
        self.eserleri_yukle()
        
    def kaydet(self, eser_id, sergi_id):
        fiyat = self.eser_odak.txtFiyat.text()
        komisyon_orani = self.eser_odak.txtKomisyonOrani.text()
        if self.eser_odak.txtFiyat.isEnabled():
            # buton aktif, dolayısıyla satışta demektir
            try:
                int(fiyat)
            except:
                QMessageBox.warning(self, "Hata", "Fiyat bir doğal sayı olmalıdır.")
                return

        else:
            fiyat = ""   

        if komisyon_orani != "" and komisyon_orani != "0":
            if self.eser_odak.txtFiyat.isEnabled() and self.eser_odak.cmbSanatcilar.currentData() is not None:
                try:
                    if int(komisyon_orani) > 100:
                        QMessageBox.warning(self, "Hata", "Komisyon oranı yüzde biçiminde olmalı.")
                        return
                except:
                    QMessageBox.warning(self, "Hata", "Komisyon oranı bir doğal sayı olmalı.")
                    return   
            else:
                QMessageBox.warning(self, "Hata", "Komisyon oranı girebilmeniz için eserin bir sanatçısı olması ve satışta olması gerekir.")
                return
                        
        # Yıl kontrolü: 
        try:
            int(self.eser_odak.txtYil.text())
        except:
            QMessageBox.warning("self", "Hata", "Geçerli bir yıl giriniz.")
            return

        if self.eser_odak.txtEserIsmi.text() == "":
            QMessageBox.warning("self", "Hata", "Eser ismini giriniz.")
            return

        if self.eser_odak.cmbSanatcilar.currentText() == "":
            self.db.komisyon_orani_iptal(eser_id)

        self.eser_odak.txtFiyat_2.setText(fiyat)
        self.eser_odak.txtKomisyonOrani_2.setText(komisyon_orani)

        yeni = {
            "eser_ismi": self.eser_odak.txtEserIsmi.text(),
            "tur": self.eser_odak.txtTur.text(),
            "yil": self.eser_odak.txtYil.text(),
            "sanatci": self.eser_odak.cmbSanatcilar.currentData(),
            "durum": self.eser_odak.cmbDurum.currentText(),
            "fiyat": fiyat,
            "komisyon_orani": self.eser_odak.txtKomisyonOrani.text(),
        }
        if sergi_id != self.eser_odak.cmbSergiler.currentData():
            self.db.esere_sergi_ata(eser_id, self.eser_odak.cmbSergiler.currentData())
            self.sergileri_listeye_yukle()

        self.db.eserler.update_one(
            {"_id": eser_id},
            {"$set": yeni}
        )

        self.eserleri_yukle()
        self.sanatcilari_listeye_yukle()
        self.listeyi_olustur(self.db.eserleri_getir())


    def musteri_islem(self, data):
        eser = self.db.eser_bul(data)
        if self.eser_odak.txtFiyat.isEnabled():
            # buton aktif, dolayısıyla satışta demektir
            try:
                int(self.eser_odak.txtFiyat.text())
            except:
                QMessageBox.warning(self, "Hata", "Fiyat bir doğal sayı olmalıdır.")
                return

        else:
            fiyat = None

        if eser["durum"] == "Satışta":
            musteri_id = self.eser_odak.cmbMusteriler.currentData()
            if musteri_id is not None: 
                self.db.esere_musteri_ata(data, musteri_id)
                self.db.eser_rezerve_et(data)
                self.eser_odak.btnMusteri.setText("Sat")

        if eser["durum"] == "Rezerve":
            current_time = datetime.now()
            self.db.eser_sat(data)     
            eser_fiyati = int(eser["fiyat"])
            if eser["komisyon_orani"] != "" :
                eser_komisyon = int(eser["komisyon_orani"])
                sanatci_kazanci = eser_fiyati * eser_komisyon / 100
            elif eser.get("sanatci") is not None:
                sanatci = self.db.sanatci_ara(eser["sanatci"])
                sanatci_komisyon = int(sanatci["komisyon_orani"])
                sanatci_kazanci = eser_fiyati * sanatci_komisyon / 100
            else:
                sanatci_kazanci = "--"

            galeri_kazanci = eser_fiyati if sanatci_kazanci == "--" else eser_fiyati - sanatci_kazanci
            satis_belgesi = {
                "eser_ismi": eser["eser_ismi"],
                "tarih":current_time,
                "musteri":eser["musteri"],
                "durum":"Satıldı",
                "tur":eser["tur"],
                "yil":eser["yil"],
                "sergi":eser["sergi"],
                "sanatci":eser["sanatci"],
                "fiyat":eser["fiyat"],
                "sanatci_kazanci":sanatci_kazanci,
                "galeri_kazanci":galeri_kazanci,
                "aciklama":eser["aciklama"]

            }
            self.db.satilan_eser_ekle(satis_belgesi)
            self.satis_grafik_guncelle()
            self.resmi_klasorden_sil(data)
            self.db.eser_sil(data)
            self.eser_odak.hide()

            self.eserleri_yukle()
            self.listeyi_olustur(self.db.eserleri_getir())
            self.satilan_eserleri_yukle()
            self.musterileri_listeye_yukle()
  

    def hizala(self, front):
        parent_center = self.frameGeometry().center()
        rect = front.frameGeometry()
        rect.moveCenter(parent_center)
        front.move(rect.topLeft())


    def eserleri_yukle(self):
        try:
            eserler = list(self.db.eserleri_getir())
            self.tablo.setColumnCount(8)
            self.tablo.setHorizontalHeaderLabels(
                ["Eser İsmi", "Tür", "Yıl", "Sergi", "Sanatçı", "Durum", "Fiyat", "Açıklama"]
            )
            self.tablo.setRowCount(len(eserler))
            for satir, eser in enumerate(eserler):
                sergi    = eser["sergi"]
                sanatci  = eser["sanatci"]
                sergi    = self.db.sergi_ara(eser["sergi"])["sergi_ismi"] if sergi is not None else "--"
                sanatci  = self.db.sanatci_ara(eser["sanatci"])["sanatci_ismi"] if sanatci is not None else "--"
                fiyat    = eser["fiyat"] if eser["fiyat"] != "" else "--"
                aciklama = eser["aciklama"] if eser["aciklama"] != "" else "--"
                degerler = [eser["eser_ismi"], eser["tur"], eser["yil"], sergi, sanatci, eser["durum"], fiyat, aciklama]
                TOOL_TIP = {0, 7}
                for sutun, deger in enumerate(degerler):
                    item = QTableWidgetItem(str(deger))
                    if (sutun in TOOL_TIP): item.setToolTip(str(deger))
                    self.tablo.setItem(satir, sutun, item)

                self.tablo.item(satir, 0).setData(Qt.UserRole, eser["_id"])
            self.tablo.resizeColumnsToContents()
            self.tablo_stretch(self.tablo)
         
        except PyMongoError as hata:
            QMessageBox.warning(self, "Hata", str(hata))
            '''
                "eser_ismi": eser["eser_ismi"],
                "durum":eser["durum"],
                "tur":eser["tur"],
                "yil":eser["yil"],
                "sergi":eser["sergi"],
                "sanatci":sanatci,
                "fiyat":eser["fiyat"],
                "sanatci_kazanci":sanatci_kazanci,
                "galeri_kazanci":galeri_kazanci,
                "aciklama":eser["aciklama"]'''
    def satilan_eserleri_yukle(self):
        try:
            eserler = list(self.db.satilan_eserleri_getir())
            self.tablo2.setColumnCount(11)
            self.tablo2.setHorizontalHeaderLabels(
                ["Eser İsmi", "Durum", "Müşteri", "Tarih", "Tür", "Yıl", "Sergi", "Sanatçı", "Fiyat", "Sanatçı Kazancı", "Galeri Kazancı", "Açıklama"]
            )
            self.tablo2.setRowCount(len(eserler))
            for satir, eser in enumerate(eserler):
                sergi   = eser["sergi"]
                sanatci = eser["sanatci"]
                sergi   = self.db.sergi_ara(eser["sergi"])["sergi_ismi"] if sergi is not None else "--"
                sanatci = self.db.sanatci_ara(eser["sanatci"])["sanatci_ismi"] if sanatci is not None else "--"
                musteri = self.db.musteri_ara(eser["musteri"])["musteri_ismi"]
                degerler = [eser["eser_ismi"], eser["durum"], musteri, eser["tarih"].strftime("%d.%m.%Y %H:%M"), eser["tur"], eser["yil"], sergi, sanatci, eser["fiyat"], eser["sanatci_kazanci"], eser["galeri_kazanci"], eser["aciklama"]]
                TOOL_TIP = {0}
                for sutun, deger in enumerate(degerler):
                    item = QTableWidgetItem(str(deger))
                    if (sutun in TOOL_TIP): item.setToolTip(str(deger))
                    self.tablo2.setItem(satir, sutun, item)

                self.tablo2.item(satir, 0).setData(Qt.UserRole, eser["_id"])
            self.tablo2.resizeColumnsToContents()
            self.tablo_stretch(self.tablo2)
        except PyMongoError as hata:
            QMessageBox.warning(self, "Hata", str(hata))

    # ortak bir metotta birleştirmek zor. Çünkü ileride farklı belge eleman idlerinin dönüştürülmesi gerekecek.
    '''def listeye_yukle(self, koleksiyon, tablo, sutun_sayisi, labels, degerler):
        tablo.setColumnCount(sutun_sayisi)
        tablo.setHorizontalHeaderLabels(labels)
        tablo.setRowCount(sutun_sayisi)
        for satir, belge in enumerate(koleksiyon):
            for sutun, deger in enumerate(degerler):
                tablo.setItem(satir, sutun, QTableWidgetItem(str(deger)))

            tablo.item(satir, 0).setData(Qt.UserRole, belge["_id"])
        tablo.resizeColumnsToContents()'''


    def sanatcilari_listeye_yukle(self):
        try:
            sanatcilar = list(self.db.sanatcilari_getir())
            self.tablo4.setColumnCount(5)
            self.tablo4.setHorizontalHeaderLabels(
                ["Sanatçı İsmi", "Telefon", "Email", "Komisyon Oranı", "Eserleri"]
            )
            self.tablo4.setRowCount(len(sanatcilar))
            for satir, sanatci in enumerate(sanatcilar):
                eserleri = list(self.db.sanatci_eserleri_getir(sanatci["_id"]))
                degerler = [sanatci["sanatci_ismi"], sanatci["sanatci_telefon"], sanatci["sanatci_email"], sanatci["komisyon_orani"], eserleri]
                TOOL_TIP = {4}
                for sutun, deger in enumerate(degerler):
                    item = QTableWidgetItem(str(deger))
                    if (sutun in TOOL_TIP): item.setToolTip(str(deger))
                    self.tablo4.setItem(satir, sutun, item)

        
                self.tablo4.item(satir, 0).setData(Qt.UserRole, sanatci["_id"])
            self.tablo4.resizeColumnsToContents()
            self.tablo_stretch(self.tablo4)
        except PyMongoError as hata:
            QMessageBox.warning(self, "Hata", str(hata))


    def musterileri_listeye_yukle(self):
        try:
            musteriler = list(self.db.musterileri_getir())
            self.tablo5.setColumnCount(5)
            self.tablo5.setHorizontalHeaderLabels(
                ["Müşteri İsmi", "Telefon", "Email", "Rezerve Eserleri", "Satın Eserleri"]
            )
            self.tablo5.setRowCount(len(musteriler))
            for satir, musteri in enumerate(musteriler):
                rezerve_eserleri = list(self.db.musteri_rezerve_eserleri_getir(musteri["_id"]))
                satin_eserleri   = list(self.db.musteri_satin_eserleri_getir(musteri["_id"]))
                degerler = [musteri["musteri_ismi"], musteri["musteri_telefon"], musteri["musteri_email"], rezerve_eserleri, satin_eserleri]
                TOOL_TIP = {3, 4}
                for sutun, deger in enumerate(degerler):
                    item = QTableWidgetItem(str(deger))
                    if (sutun in TOOL_TIP): item.setToolTip(str(deger))
                    self.tablo5.setItem(satir, sutun, item)

                self.tablo5.item(satir, 0).setData(Qt.UserRole, musteri["_id"])
            self.tablo5.resizeColumnsToContents()
            self.tablo_stretch(self.tablo5)
        except PyMongoError as hata:
            QMessageBox.warning(self, "Hata", str(hata))
    

    def sergileri_listeye_yukle(self):
        try:
            sergiler = list(self.db.sergileri_getir())
            self.tablo6.setColumnCount(5)
            self.tablo6.setHorizontalHeaderLabels(
                ["Sergi İsmi", "Renk", "Başlangıç Tarihi", "Bitiş Tarihi", "Eserleri"]
            )
            self.tablo6.setRowCount(len(sergiler))
            for satir, sergi in enumerate(sergiler):
                eserleri = list(self.db.sergideki_eserleri_getir(sergi["_id"]))
                degerler = [sergi["sergi_ismi"], sergi["renk"], sergi["baslangic_tarihi"], sergi["bitis_tarihi"], eserleri]
                TOOL_TIP = {4}
                for sutun, deger in enumerate(degerler):
                    item = QTableWidgetItem(str(deger))
                    if (sutun in TOOL_TIP): item.setToolTip(str(deger))
                    self.tablo6.setItem(satir, sutun, item)

                self.tablo6.item(satir, 0).setData(Qt.UserRole, sergi["_id"])
            self.tablo6.resizeColumnsToContents()
            self.tablo_stretch(self.tablo6)
        except PyMongoError as hata:
            QMessageBox.warning(self, "Hata", str(hata))


    def ziyaretleri_listeye_yukle(self):

        try:
            ziyaretler = list(self.db.ziyaretleri_getir())
            self.tablo3.setColumnCount(2)
            self.tablo3.setHorizontalHeaderLabels(
                ["Ziyaret Sayısı", "Tarih"],
            )
            self.tablo3.setRowCount(len(ziyaretler))
            for satir, ziyaret in enumerate(ziyaretler):
                degerler = [ziyaret["ziyaretci_sayisi"], ziyaret["tarih"].strftime("%d.%m.%Y %H:%M")]
                for sutun, deger in enumerate(degerler):
                    self.tablo3.setItem(satir, sutun, QTableWidgetItem(str(deger)))

                self.tablo3.item(satir, 0).setData(Qt.UserRole, ziyaret["_id"])
            
            for satir in range(self.tablo3.rowCount()):
                hucre = self.tablo3.item(satir, 0)
                if hucre is not None:
                    hucre.setTextAlignment(Qt.AlignCenter)
            
            self.tablo3.resizeColumnsToContents()
            self.tablo_stretch(self.tablo3)
        except PyMongoError as hata:
            QMessageBox.warning(self, "Hata", str(hata))


    def pencere_ac(self, w):
        self.hizala(w)
        w.show()
        w.raise_()



    def hucre_kenari(self):
        genislik = self.liste.viewport().width() - self.CUBUK_PAYI

        print(self.liste.viewport().width())
        return max(120, min(genislik // self.SUTUN, 170))



    def listeyi_olustur(self, eserler):
        self.kenar = self.hucre_kenari()
        print("Sütun: ", self.SUTUN, " kenar: ", self.kenar)
        self.ikon = self.kenar - self.BOSLUK * 2

        self.liste.clear()
        self.liste.setIconSize(QtCore.QSize(self.ikon, self.ikon))
        # eser adı için ikonun altında 30px
        self.liste.setGridSize(QtCore.QSize(self.kenar+60, self.kenar+40))
        
        #eserler = list(self.db.eserleri_getir())

        for eser in eserler:
            self.listeye_ekle(eser)

    

    def listeye_ekle(self, eser):
        yol        = eser["yol"]
        eser_ismi  = eser["eser_ismi"]
        sergi_ismi = eser["sergi"]

        item = QtWidgets.QListWidgetItem(QtGui.QIcon(kare_yap(yol, self.ikon)), eser_ismi)
        item.setTextAlignment(QtCore.Qt.AlignHCenter)
        item.setToolTip(eser_ismi)

        if sergi_ismi != None:
            sergi = self.db.sergi_ara(sergi_ismi)
            renk  = sergi["renk"]
            item.setForeground(QColor(*renk))

        item.setData(Qt.UserRole, eser["_id"])
        self.liste.addItem(item)


    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.genislik_kontrol()

    def genislik_kontrol(self):
        self.currentWidth = self.liste.viewport().width()
        if abs(self.listeWidth - self.currentWidth) >= 100:
            self.listeWidth = self.currentWidth
            self.listeyi_olustur(self.db.eserleri_getir())
       



    def eser_secildi(self, item):
        pass

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()


class EkleWidget(QWidget):

    veri_gonderildi = pyqtSignal(str, str, str, str, object, object, str, str, str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_DIR / "ekran-eser-olustur.ui", self)
        self.setWindowFlag(Qt.Window)
        self.resim_yolu = ""
        self.cmbDurum.setCurrentText("Satılık değil")
        self.btnResimEkle.clicked.connect(self.resim_sec)
        self.btnGonder.clicked.connect(self.gonder)
        self.cmbDurum.currentTextChanged.connect(self.durum_degisti)
        completer_yap(self.cmbSanatcilar)
        completer_yap(self.cmbSergiler)
        self.durum_degisti(self.cmbDurum.currentText())

    def resim_sec(self):
        yol, _ = QFileDialog.getOpenFileName(
            self,
            "Resim Seç",
            str(Path.home()),
            "Resimler (*.png *.jpg *.jpeg *.bmp)")
        if yol: 
            self.resim_yolu = yol


    def resmi_kopyala(self, kaynak_yol):
        kaynak = Path(kaynak_yol)
        yeni_ad = f"{uuid.uuid4().hex}{kaynak.suffix.lower()}"
        hedef = IMAGES_DIR / yeni_ad
        shutil.copy2(kaynak, hedef)
        return str(hedef)
    

    def durum_degisti(self, secim:str):
        satilik_mi = secim == "Satışta"
        self.txtFiyat.setEnabled(satilik_mi)
        if not satilik_mi:
            self.txtFiyat.clear()

    def gonder(self):
        if self.txtFiyat.isEnabled():
            # buton aktif, dolayısıyla satışta demektir
            try:
                int(self.txtFiyat.text())
                fiyat = self.txtFiyat.text()
            except:
                QMessageBox.warning(self, "Hata", "Fiyat bir doğal sayı olmalıdır.")
                return
        else: 
            fiyat = None

        eser_ismi = self.txtEserIsmi.text()
        tur = self.txtTur.text()
        yil = self.txtYil.text()
        sanatci = self.cmbSanatcilar.currentData()
        sergi = self.cmbSergiler.currentData()
        durum = self.cmbDurum.currentText()  
        komisyon_orani = self.txtKomisyonOrani.text()
        aciklama = self.txtAciklama.text()

        if self.resim_yolu == "":
            QMessageBox.warning(self, "Hata", "Eser resmini seçiniz.")

        if eser_ismi == "":
            QMessageBox.warning(self, "Hata", "Eser ismini giriniz.")
            return

        if yil == "":
            QMessageBox.warning(self, "Hata", "Eser yılını giriniz.")
            return
        else:
            try:
                int(yil)
            except:
                QMessageBox.warning(self, "Hata", "Geçerli bir yıl giriniz.")
                return

        if tur == "":
            QMessageBox.warning(self, "Hata", "Eser türünü giriniz.")
            return

        if komisyon_orani == "": komisyon_orani = None
        else:
            if self.txtFiyat.isEnabled() and sanatci is not None:
                try:
                    komisyon_orani = int(komisyon_orani)
                    if komisyon_orani > 100:
                        QMessageBox.warning(self, "Hata", "Komisyon oranı yüzde biçiminde olmalı.")
                        return
                except:
                    QMessageBox.warning(self, "Hata", "Komisyon oranı bir doğal sayı olmalı.")
                    return
            else:
                QMessageBox.warning(self, "Hata", "Komisyon oranı girebilmeniz için eserin bir sanatçısı olması ve satışta olması gerekir.")
                return


        hedef = self.resmi_kopyala(self.resim_yolu)
        self.veri_gonderildi.emit(hedef, eser_ismi, tur, yil, sanatci, sergi, durum, fiyat, komisyon_orani, aciklama)
        self.resim_yolu = ""
        self.close()



class EserOdak(QWidget):
    def __init__(self, eser, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_DIR / "eser_odak.ui", self)
        self.setWindowFlag(Qt.Window)
        print(eser["yol"])

        self.cmbDurum.addItem("Satılık değil")
        self.cmbDurum.addItem("Satışta")
        self.cmbDurum.addItem("Rezerve")
        item = self.cmbDurum.model().item(self.cmbDurum.findText("Rezerve"))
        item.setFlags(item.flags() & ~Qt.ItemIsEnabled)
        self.eser = Database.eser_ara
        self.pixmap = QPixmap(str(eser["yol"]))
        if self.pixmap.isNull():
            return


        completer_yap(self.cmbSanatcilar)
        completer_yap(self.cmbSergiler)
        completer_yap(self.cmbMusteriler)
        
        self.lblResim.setAlignment(Qt.AlignCenter)
        self.guncelle_resim()


    def guncelle_resim(self):
        self.lblResim.setPixmap(
            self.pixmap.scaled(
                self.lblResim.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
        )


class ZiyaretciOlustur(QWidget):
    veri_gonderildi = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_DIR / "ziyaretci-olustur.ui", self) 
        self.btnKaydet.clicked.connect(self.kaydet)

    def kaydet(self):
        ziyaretci_sayisi = self.txtZiyaret.text()

        if ziyaretci_sayisi == "":
            QMessageBox.warning(self, "Hata", "Ziyaret sayısı boş bırakılamaz..")

        else:
            try:
                ziyaretci_sayisi = int(ziyaretci_sayisi)
            except:
                QMessageBox.warning(self, "Hata", "Ziyaret sayısını doğru giriniz.")
                return
            self.veri_gonderildi.emit(ziyaretci_sayisi)

class SergiOlustur(QWidget):

    veri_gonderildi = pyqtSignal(object, str, tuple, str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_DIR / "sergi-olustur.ui", self)
        self.cmbSergiler.addItem("Yeni Sergi", None)
        self.cmbSergiler.setCurrentText("Yeni Sergi")
        self.btnKaydet.clicked.connect(self.kaydet)
        self.renkler = {self.btnR1:(239, 41, 41), self.btnR2:(252, 233, 79), self.btnR3:(138, 226, 52), self.btnR4:(52, 226, 226), self.btnR5:(173, 127, 168)}
        self.dateBaslangic.setDisplayFormat("dd.MM.yyyy")
        self.dateBitis.setDisplayFormat("dd.MM.yyyy")
        completer_yap(self.cmbSergiler)

    def kaydet(self):
        self.id = self.cmbSergiler.currentData()
        self.sergi_ad = self.txtSergiAd.text()
        for renk in self.renkler: 
            if renk.isChecked():
                self.renk = self.renkler[renk]
                break
        self.baslangic_tarihi = self.dateBaslangic.date().toString("dd.MM.yyyy")
        self.bitis_tarihi = self.dateBitis.date().toString("dd.MM.yyyy")

        # tarih kontrolleri, baslangic tarihi bugünden önce olabilir, bitiş tarihi bugünden önce olamaz.
        # veriler tam mı kontrolü yapılsın
        print(self.id, self.sergi_ad, self.renk, self.baslangic_tarihi, self.bitis_tarihi)
        self.veri_gonderildi.emit(self.id, self.sergi_ad, self.renk, self.baslangic_tarihi, self.bitis_tarihi)


class MusteriOlustur(QWidget):
    veri_gonderildi = pyqtSignal(object, str, str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_DIR / "musteri-olustur.ui", self)
        self.cmbMusteriler.addItem("Yeni Müşteri", None)
        self.cmbMusteriler.setCurrentText("Yeni Müşteri")
        completer_yap(self.cmbMusteriler)
        self.btnKaydet.clicked.connect(self.kaydet)

    def kaydet(self):
        self.id = self.cmbMusteriler.currentData()
        self.isim = self.txtMusteriAdi.text()
        self.telefon = self.txtTelefon.text()
        self.email = self.txtEmail.text()

        self.veri_gonderildi.emit(self.id, self.isim, self.telefon, self.email)


class SanatciOlustur(QWidget):
    veri_gonderildi = pyqtSignal(object, str, str, str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_DIR / "sanatci-olustur.ui", self)
        self.cmbSanatcilar.addItem("Yeni Sanatçı", None)
        self.cmbSanatcilar.setCurrentText("Yeni Sanatçı")
        self.btnKaydet.clicked.connect(self.kaydet)
        completer_yap(self.cmbSanatcilar)

    def kaydet(self):
        self.id = self.cmbSanatcilar.currentData()
        self.isim = self.txtSanatciAdi.text()
        self.telefon = self.txtTelefon.text()
        self.email = self.txtEmail.text()
        self.komisyon_orani = self.txtKomisyonOrani.text()

        if self.komisyon_orani != "":
            try:
                int(self.txtKomisyonOrani.text())
            except:
                QMessageBox.warning(self, "Hata", "Komisyon oranı bir doğal sayı olmalı.")
        else:
            self.komisyon_orani = ""

        self.veri_gonderildi.emit(self.id, self.isim, self.telefon, self.email, self.komisyon_orani)

        # Kontroller eklenecek.

class Canvas(FigureCanvas):
    def __init__(self, parent=None):
        fig = Figure(figsize=(6, 4), dpi=100)
        self.ax = fig.add_subplot(111)
        super().__init__(fig)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Expanding)

    def ciz(self, etiketler, degerler):
        self.ax.clear()
        self.cubuklar = self.ax.bar(etiketler, degerler, color = "#d6ede9")
        
        self.ax.set_xlim(-0.5, len(etiketler) - 0.5) 
        self.ax.set_ylim(bottom=0)

        self.ax.set_title("Son 15 Gün Satış Sayısı", color="#fff")
        self.ax.set_ylabel("Satış", color="#fff")
        self.ax.tick_params(axis="both", colors="#fff")
        self.ax.yaxis.get_major_locator().set_params(integer=True)
        #self.figure.tight_layout()
        self.figure.subplots_adjust(left=0.10, right=0.96, top=0.88, bottom=0.15)

        self.figure.set_facecolor("#1a232a")
        self.ax.set_facecolor("#1a232a")
        for spine in self.ax.spines.values():
            spine.set_color("#e0f2ef")
        self.draw()


class Canvas2(FigureCanvas):
    def __init__(self, parent=None):
        fig = Figure(figsize=(6, 4), dpi=100)
        self.ax = fig.add_subplot(111)
        super().__init__(fig)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Expanding)

    def ciz(self, etiketler, degerler):
        self.ax.clear()
        self.cizgi, = self.ax.plot(etiketler, degerler, color = "#f3dcd5", marker="o", linewidth=2)

        self.ax.set_xlim(-0.5, len(etiketler) - 0.5) 
        self.ax.set_ylim(bottom=0)
        
        self.ax.set_title("Son 15 Gün Ziyaret Sayısı", color="#fff")
        self.ax.set_ylabel("Ziyaret", color="#fff")
        self.ax.tick_params(axis="both", colors="#fff")
        self.ax.yaxis.get_major_locator().set_params(integer=True)
        #self.figure.tight_layout()
        self.figure.subplots_adjust(left=0.10, right=0.96, top=0.88, bottom=0.15)

        self.figure.set_facecolor("#1a232a")
        self.ax.set_facecolor("#1a232a")
        for spine in self.ax.spines.values():
            spine.set_color("#e0f2ef")
        self.draw()




if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = Ekran()
    pencere.show()
    sys.exit(app.exec_())