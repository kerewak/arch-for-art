import sys
from PyQt5 import uic
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox
)
from pages.ana_ekran import Ekran

KULLANICI_AD = "Kerem"
PAROLA = "12345"

class Giris_Ekrani(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("ui/giris_ekrani.ui", self)
        self.btnGiris.clicked.connect(self.bekle)


    def kontrol(self):
        onay = False
        girilen_ad = self.txtKullanici.text()
        girilen_parola = self.txtParola.text()

        if (girilen_ad == KULLANICI_AD 
            and girilen_parola == PAROLA):
            onay = True         
                         
        self.giris(onay)    

    
    def bekle(self):
        self.setEnabled(False)
        QTimer.singleShot(800, lambda: self.kontrol()) 
  

    def giris(self, onay):
        self.setEnabled(True)
        if onay: 
            self.lblDurum.setText("Giriş yapılıyor...") 
            self.ekran = Ekran()
            self.ekran.show()

        else:
            QMessageBox.warning(self, "Hata", "Giriş bilgisi hatalı.")
            self.lblDurum.setText("Giriş bilgisi hatalı.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = Giris_Ekrani()
    pencere.show()
    sys.exit(app.exec_())