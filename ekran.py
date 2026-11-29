import sys
from PyQt5 import uic, QtWidgets, QtCore, QtGui
from PyQt5.QtCore import QTimer, pyqtSignal, Qt
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QTableWidgetItem,
    QFileDialog
)
from PyQt5.QtGui import QPixmap, QIcon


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
        uic.loadUi("ui/ekran.ui", self)

        self.liste = self.listEser
        self.ekle  = EkleWidget(self)
        self.ekle.veri_gonderildi.connect(self.eser_ekle)

        self.liste.itemClicked.connect(self.eser_secildi)
        self.btnEserEkle.clicked.connect(self.ekle_penceresi_ac)

        self.eserler = [] # [(yol, ad), ...]

        self.eserler_list = []


    def tablo_ekle(self, yol, ad):
        self.eserler_list.append((yol, ad))
        self.tablo_olustur(self.eserler_list)


    def tablo_olustur(self, list):
        self.tablo1.setColumnCount(2)
        self.tablo1.setHorizontalHeaderLabels(["Yol", "Ad"])

        self.tablo1.setRowCount(len(self.eserler))

        for satir, (yol, ad) in enumerate(self.eserler):
            for sutun, deger in enumerate((yol, ad)):
                self.tablo1.setItem(satir, sutun, QTableWidgetItem(deger))


    def ekle_penceresi_ac(self):
        self.ekle.show()
        self.ekle.raise_()

    
    def eser_ekle(self, yol, ad):
        self.eserler.append((yol, ad))
        self.tablo_ekle(yol, ad)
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
        self.liste.setGridSize(QtCore.QSize(kenar+60, kenar+30))

        for yol, ad in self.eserler:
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

    veri_gonderildi = pyqtSignal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi("ui/ekran-eser-olustur.ui", self)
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
        text = self.txtEserIsmi.text()
        if text and self.resim_yolu:
            self.veri_gonderildi.emit(self.resim_yolu, text)
            self.txtEserIsmi.clear()
            self.resim_yolu = ""
            self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = Ekran()
    pencere.show()
    sys.exit(app.exec_())