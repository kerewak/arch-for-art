import sys
from PyQt5 import uic
from PyQt5.QtCore import QTimer, pyqtSignal, Qt
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QTableWidgetItem,
    QFileDialog
)
from PyQt5.QtGui import QPixmap, QIcon


class Ekran(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("ekran.ui", self)

        self.ekle_widget = EkleWidget(self)
        self.ekle_widget.veri_gonderildi.connect(self.bekle)

        self.btnEserOlustur.clicked.connect(self.eserWidget)


    def eserWidget(self):
        self.ekle_widget.show()
        self.ekle_widget.raise_()
        self.ekle_widget.activateWindow()

    
    def eserOlustur(self, yol, text):
        self.setEnabled(True)

        self.tableWidget.insertRow(0)

        pixmap = QPixmap(yol)
        item = QTableWidgetItem(QIcon(pixmap), str(text))   
        self.tableWidget.setItem(0, 0, item)

    
    def bekle(self, image, text):
        self.setEnabled(False)
        QTimer.singleShot(800, lambda: self.eserOlustur(image, text)) 
  


class EkleWidget(QWidget):

    veri_gonderildi = pyqtSignal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        uic.loadUi("ekran-eser-olustur.ui", self)
        self.setWindowFlag(Qt.Window)

        self.btnResimEkle.clicked.connect(self.resim_sec)
        self.btnGonder.clicked.connect(self.gonder)
        
        
    def bekle(self):
        self.setEnabled(False)
        QTimer.singleShot(800, lambda: self.resim_sec()) 

      
    def resim_sec(self):
        yol, _ = QFileDialog.getOpenFileName(
            self,
            "Resim Seç",
            "",
            "Resimler (*.png *.jpg *.jpeg *.bmp)"
        )

        if yol:
            self.resim_yolu = yol

           
    def gonder(self):
        text = self.txtEserIsmi.text()
        yol = self.resim_yolu

        if text != "" and yol:
            self.veri_gonderildi.emit(yol, text)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = Ekran()
    pencere.show()
    sys.exit(app.exec_())