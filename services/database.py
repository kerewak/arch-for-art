from pymongo import MongoClient

URI = "mongodb+srv://keremakdeniz78_db_user:2HceRvfRcr9YUc5B@cluster0.vzuvesr.mongodb.net/"


class Database:
    def __init__(self):
        self.client = MongoClient(URI, ServerSelectionTimeoutMS = 4000)
        self.check_connection()
        self.db = self.client["arch_db"]
        self.collection_olustur()
        self.eserler = self.db["eserler"]
        self.sergiler = self.db["sergiler"]
        self.sanatcilar = self.db["sanatcilar"]
        self.musteriler = self.db["musteriler"]
        self.hesaplar = self.db["hesaplar"]


    def collection_olustur(self):
        for name in ('eserler', 'sergiler', 'sanatcilar', 'musteriler', 'hesaplar'):
            if name not in self.db.list_collection_names():
                self.db.create_collection(name)
                # Burası uygulamanın ilk kez açılması anlamına geliyor, buraya default
                # eserleri ve sergileri ekleyebilirim.


    def sergileri_getir(self):
        pass

    def sergi_ekle(self, sergi):
        self.sergiler.insert_one(sergi)


    def eser_bul(self,eser_id):
        return self.db.eserler.find_one({"_id":eser_id})



    def eserleri_getir(self):
        return self.db.eserler.find()


    def eser_ekle(self, eser):
        self.db.eserler.insert_one(eser)


    def check_connection(self):
        self.client.admin.command("ping")