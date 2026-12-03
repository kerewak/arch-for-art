import sys
from PyQt5.QtWidgets import QApplication, QMessageBox
from pymongo.errors import PyMongoError
from services.database import check_connection, client
from pages.ana_ekran import Ekran

app = QApplication(sys.argv)
try:
    check_connection()
except PyMongoError as error:
    QMessageBox.critical(None, "Bağlantı Hatası", "MongoDB çalışıyor mu?\n" + str(error))
    sys.exit(1)

app.aboutToQuit.connect(client.close)
window = Ekran()
window.show()
sys.exit(app.exec_())