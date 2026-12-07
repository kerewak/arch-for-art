import sys
from PyQt5 import uic, QtWidgets, QtCore, QtGui
from PyQt5.QtCore import pyqtSignal, Qt, QDate, QTime, QDateTime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QMessageBox, QTableWidgetItem, QFileDialog
)
from PyQt5.QtGui import QPixmap, QIcon
from pathlib import Path

from pymongo.errors import PyMongoError

from services.database import Database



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
        self.db    = Database()
        self.ekle  = EkleWidget(self)
        self.ekle.veri_gonderildi.connect(self.eser_kaydet)

        self.liste.itemClicked.connect(self.eser_secildi)
        self.btnEserEkle.clicked.connect(self.ekle_penceresi_ac)
        self.listEser.itemDoubleClicked.connect(self.cift_tiklandi)

        #self.btnPaketYukle.clicked.connect(self.eser_verisi_ekle)
        #self.btnPaketIndir.clicked.connect(self.eser_verisi_indir)


        self.listeyi_olustur()
        self.eserleri_yukle()
     



    def sergi_olustur(self, sergi_ismi, renk, eserler):
        sergi = {
            "sergi_ismi": sergi_ismi,
            "renk"      : renk,
            "eserler"   : eserler
        }

        self.db.sergi_ekle(sergi)



    def eser_kaydet(self, yol, eser_ismi, yil, tur, durum, fiyat, aciklama):
        eser = {
            "yol"      : yol,
            "eser_ismi": eser_ismi,
            "yil"      : yil,
            "tur"      : tur,
            "durum"    : durum,
            "fiyat"    : fiyat,
            "aciklama" : aciklama
        }
        self.db.eser_ekle(eser)
        self.listeye_ekle(eser)
        self.eserleri_yukle()


    def cift_tiklandi(self, item):
        #self.eser_odak.setWindowOpacity(0.7)
        #self.eser_odak.setAttribute(Qt.WA_TranslucentBackground)     # arka plan saydam olur
        #self.eser_odak.setStyleSheet("#label {background-color: rgba(0, 0, 0, 150);}")
        data = item.data(Qt.UserRole)
        eser = self.db.eser_bul(data)
        self.eser_odak  = EserOdak(eser["yol"])

        self.saydam_yap(self.eser_odak, 0.7, (0, 0, 0, 150))
        self.hizala(self.eser_odak)
        self.eser_odak.show()



    def saydam_yap(self, w, opacity, rgba) :
        w.setWindowOpacity(opacity)
        w.setAttribute(Qt.WA_TranslucentBackground)     # arka plan saydam olur
        w.setStyleSheet(f"#label{{background-color: rgba{rgba};}}")
    

    def hizala(self, front):
        parent_center = self.frameGeometry().center()
        rect = front.frameGeometry()
        rect.moveCenter(parent_center)
        front.move(rect.topLeft())


    def eserleri_yukle(self):
        try:
            eserler = list(self.db.eserleri_getir())
            self.tablo.setColumnCount(6)
            self.tablo.setHorizontalHeaderLabels(
                ["Eser İsmi", "Yıl", "Tür", "Durum", "Fiyat", "Açıklama"]
            )
            self.tablo.setRowCount(len(eserler))
            for satir, eser in enumerate(eserler):
                degerler = [eser["eser_ismi"], eser["yil"], eser["tur"], eser["durum"], eser["fiyat"], eser["aciklama"]]

                for sutun, deger in enumerate(degerler):
                    self.tablo.setItem(satir, sutun, QTableWidgetItem(str(deger)))

                self.tablo.item(satir, 0).setData(Qt.UserRole, eser["_id"])
            self.tablo.resizeColumnsToContents()            
        except PyMongoError as hata:
            QMessageBox.warning(self, "Hata", str(hata))


    def ekle_penceresi_ac(self):
        self.saydam_yap(self.ekle, 0.7, (0, 0, 0, 150))
        self.hizala(self.ekle)
        self.ekle.show()
        self.ekle.raise_()



    def hucre_kenari(self):
        genislik = self.liste.viewport().width() - self.CUBUK_PAYI

        print(self.liste.viewport().width())
        return max(120, min(genislik // self.SUTUN, 170))



    def listeyi_olustur(self):
        self.kenar = self.hucre_kenari()
        print("Sütun: ", self.SUTUN, " kenar: ", self.kenar)
        self.ikon = self.kenar - self.BOSLUK * 2

        self.liste.clear()
        self.liste.setIconSize(QtCore.QSize(self.ikon, self.ikon))
        # eser adı için ikonun altında 30px
        self.liste.setGridSize(QtCore.QSize(self.kenar+60, self.kenar+40))
        
        eserler = list(self.db.eserleri_getir())

        for eser in eserler:
            self.listeye_ekle(eser)

 

    def listeye_ekle(self, eser):
        yol       = eser["yol"]
        eser_ismi = eser["eser_ismi"]

        item = QtWidgets.QListWidgetItem(QtGui.QIcon(kare_yap(yol, self.ikon)), eser_ismi)
        item.setTextAlignment(QtCore.Qt.AlignHCenter)
        item.setData(QtCore.Qt.UserRole, yol)
        item.setToolTip(eser_ismi)
        item.setData(Qt.UserRole, eser["_id"])
        self.liste.addItem(item)


    def resizeEvent(self, event):
        super().resizeEvent(event)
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
    def __init__(self, resim, parent=None):
        super().__init__(parent)
        uic.loadUi(UI_DIR / "eser_odak.ui", self)
        self.setWindowFlag(Qt.Window)
        print(resim)

        self.pixmap = QPixmap(str(resim))
        if self.pixmap.isNull():
            return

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



if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = Ekran()
    pencere.show()
    sys.exit(app.exec_())