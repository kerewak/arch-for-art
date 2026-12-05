import sys
from PyQt5 import uic, QtWidgets, QtCore, QtGui
from PyQt5.QtCore import QTimer, pyqtSignal, Qt
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QTableWidgetItem,
    QFileDialog, QGraphicsOpacityEffect,
)
from PyQt5.QtGui import QPixmap, QIcon
from pathlib import Path
from services import database

from dataclasses import dataclass

UI_DIR = Path(__file__).resolve().parent.parent / "ui"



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

    def __init__(self):
        super().__init__()
        uic.loadUi(UI_DIR / "ekran.ui", self)

        self.liste = self.listEser
        self.ekle  = EkleWidget(self)
        self.eser_odak  = EserOdak(self)
        self.ekle.veri_gonderildi.connect(self.eser_ekle)

        self.liste.itemClicked.connect(self.eser_secildi)
        self.btnEserEkle.clicked.connect(self.ekle_penceresi_ac)
        self.listEser.itemDoubleClicked.connect(self.cift_tiklandi)

        self.btnPaketYukle.clicked.connect(self.eser_verisi_ekle)
        self.btnPaketIndir.clicked.connect(self.eser_verisi_indir)

        self.eserler = [] # [(yol, ad), ...]
        self.eserler_list = []
    

    def baslat(self):
        pass


    def eser_verisi_indir(self):
        self.eserler = []
        self.eserler_list = []
        for veri in database.eserler.find():
            print(veri)

            self.eserler_list.append((veri["yol"], veri["eser_ismi"]))
            self.eserler.append(list(veri.values())[1:])

    
        self.tablo_olustur(self.eserler)
        self.listeyi_olustur()


    def eser_verisi_ekle(self):
        belgeler = []
        for veri in self.eserler:
                belge = {
                    "yol"       : veri[0],
                    "eser_ismi" : veri[1],
                    "yil"       : veri[2],
                    "tur"       : veri[3],
                    "fiyat"     : veri[4],
                    "durum"     : veri[5],
                    "aciklama"  : veri[6]
                }
                belgeler.append(belge)

        database.eserler.insert_many(belgeler)
        




    def cift_tiklandi(self):
        #self.eser_odak.setWindowOpacity(0.7)
        #self.eser_odak.setAttribute(Qt.WA_TranslucentBackground)     # arka plan saydam olur
        #self.eser_odak.setStyleSheet("#label {background-color: rgba(0, 0, 0, 150);}")

        self.saydam_yap(self.eser_odak, 0.7, (0, 0, 0, 150))
        self.hizala(self.eser_odak)
        self.eser_odak.show()


    def saydam_yap(self, w, opacity, rgba) :
        w.setWindowOpacity(opacity)
        w.setAttribute(Qt.WA_TranslucentBackground)     # arka plan saydam olur
        w.setStyleSheet(f"#label {{background-color: rgba{rgba};}}")
    

    def hizala(self, front):
        parent_center = self.frameGeometry().center()
        rect = front.frameGeometry()
        rect.moveCenter(parent_center)
        front.move(rect.topLeft())



    def tablo_ekle(self, yol, ad):
        self.eserler_list.append([yol, ad])
        self.tablo_olustur(self.eserler)


    def tablo_olustur(self, list):
        self.tablo.setColumnCount(7)
        self.tablo.setHorizontalHeaderLabels(["Yol", "Eser İsmi", "Yıl", "Tür", "Durum", "Fiyat", "Açıklama"])
        # eser_ismi, yil, tur, durum, fiyat, aciklama verilerini eser listesine ekle

        self.tablo.setRowCount(len(list))

        for satir, (yol, ad, yil, tur, durum, fiyat, aciklama) in enumerate(list):
            for sutun, deger in enumerate((yol, ad, yil, tur, durum, fiyat, aciklama)):
                self.tablo.setItem(satir, sutun, QTableWidgetItem(deger))


    def ekle_penceresi_ac(self):
        self.saydam_yap(self.ekle, 0.7, (0, 0, 0, 150))
        self.hizala(self.ekle)
        self.ekle.show()
        self.ekle.raise_()

    
    def eser_ekle(self, yol, eser_ismi, yil, tur, fiyat, durum, aciklama):
        self.eserler.append([yol, eser_ismi, yil, tur, fiyat, durum, aciklama])
        self.tablo_ekle(yol, eser_ismi)
        self.listeyi_olustur()


    def hucre_kenari(self):
        genislik = self.liste.viewport().width() - self.CUBUK_PAYI

        print(self.liste.viewport().width())
        return max(120, min(genislik // self.SUTUN, 170))


    def listeyi_olustur(self):
        kenar = self.hucre_kenari()
        print("Sütun: ", self.SUTUN, " kenar: ", kenar)
        ikon = kenar - self.BOSLUK * 2

        self.liste.clear()
        self.liste.setIconSize(QtCore.QSize(ikon, ikon))
        # eser adı için ikonun altında 30px
        self.liste.setGridSize(QtCore.QSize(kenar+60, kenar+40))

        for yol, ad in self.eserler_list:
            item = QtWidgets.QListWidgetItem(QtGui.QIcon(kare_yap(yol, ikon)), ad)
            item.setTextAlignment(QtCore.Qt.AlignHCenter)
            item.setData(QtCore.Qt.UserRole, yol)
            item.setToolTip(ad)
            self.liste.addItem(item)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.eserler:
            self.listeyi_olustur()

    def eser_secildi(self, item):
        pass

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()


class EkleWidget(QWidget):

    veri_gonderildi = pyqtSignal(str, str, str, str, str, int, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_DIR / "ekran-eser-olustur.ui", self)
        self.setWindowFlag(Qt.Window)
        self.resim_yolu = ""

        self.btnResimEkle.clicked.connect(self.resim_sec)
        self.btnGonder.clicked.connect(self.gonder)
        

    def resim_sec(self):
        yol, _ = QFileDialog.getOpenFileName(
            self,
            "Resim Seç", "",
            "Resimler (*.png *.jpg *.jpeg *.bmp)")
        if yol: 
            self.resim_yolu = yol

           
    def gonder(self):
        eser_ismi = self.txtEserIsmi.text()
        yil = self.txtYil.text()
        tur = self.txtTur.text()
        fiyat = self.txtFiyat.text()
        durum = self.cmbDurum.currentText()
        aciklama = self.txtAciklama.text()

        if eser_ismi and self.resim_yolu:
            self.veri_gonderildi.emit(self.resim_yolu, eser_ismi, yil, tur, durum, fiyat, aciklama)
            self.resim_yolu = ""
            self.close()



class EserOdak(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_DIR / "eser_odak.ui", self)
        self.setWindowFlag(Qt.Window)



if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = Ekran()
    pencere.show()
    sys.exit(app.exec_())