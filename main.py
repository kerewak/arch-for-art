import sys
from PyQt5.QtWidgets import QApplication, QMessageBox
from pymongo.errors import PyMongoError
from services.database import Database
from pages.ana_ekran import Ekran
from pages.giris_ekrani import Giris_Ekrani



class Main:
    def __init__(self):
        self.db = Database()
        self.db.check_connection()
    


if __name__ == "__main__":
    app = QApplication(sys.argv)
    try:
        pencere = Ekran()
        #pencere = Giris_Ekrani()
        pencere.show()
    except PyMongoError as hata:
        QMessageBox.critical(None, 'MongoDB Bağlantı Hatası', str(hata))
        sys.exit(1)
    sys.exit(app.exec_())
    
