import sys
import hashlib
from PyQt5 import uic
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox
)
from pages.ana_ekran import Ekran
from services.database import Database

KULLANICI_AD = "Kerem"
PAROLA = "12345"

class Giris_Ekrani(QMainWindow):
    def __init__(self):
        super().__init__()
        title = "Arch for Art"
        self.setWindowTitle(title)
        uic.loadUi("ui/giris_ekrani.ui", self)
        self.db = Database()
        self.btnGiris.clicked.connect(self.giris)
        self.btnKayit.clicked.connect(self.kayit)
        self.kullanicilar = self.db.kullanicilari_getir()


    def sifrele(self, parola):
        hash_object = hashlib.sha256(parola.encode())
        return hash_object.hexdigest()

    def giris(self):
        girilen_ad = self.txtKullanici.text()
        girilen_parola = self.sifrele(self.txtParola.text())
        print(girilen_parola)
        self.kullanici = self.db.kullanici_kontrol(girilen_ad, girilen_parola)
        if self.kullanici is None: self.giris_yap(False)
        else: self.giris_yap(True)    


    def kayit(self):
        girilen_ad = self.txtKullanici.text()
        girilen_parola = self.sifrele(self.txtParola.text())
        print(girilen_parola)
        self.kullanici = self.db.kullanici_ara(girilen_ad)
        if self.kullanici is None: 
            self.kullanici_olustur(girilen_ad, girilen_parola)
            self.kayit_yap(True)
        else: self.kayit_yap(False)    



    def kullanici_olustur(self, kullanici_adi, parola):
        kullanici = {  
            "kullanici_adi": kullanici_adi,
            "parola": parola
        }
        self.db.kullanici_ekle(kullanici)
    

    def kayit_yap(self, onay):
        if onay: self.lblDurum.setText("Kayıt yapıldı.")
        else:
            QMessageBox.warning(self, "Hata", "Kullanıcı ismi zaten var.")
            self.lblDurum.setText("Kullanıcı ismi zaten var.")
 


    def giris_yap(self, onay):
        if onay: 
            self.lblDurum.setText("Giriş yapılıyor...") 
            self.ekran = Ekran(self.kullanici["_id"])
            self.ekran.show()
            self.hide()

        else:
            QMessageBox.warning(self, "Hata", "Giriş bilgisi hatalı.")
            self.lblDurum.setText("Giriş bilgisi hatalı.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = Giris_Ekrani()
    pencere.show()
    sys.exit(app.exec_())