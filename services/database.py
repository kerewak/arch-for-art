from pymongo import MongoClient
from datetime import datetime, timedelta
from pathlib import Path 
import json


URI = "mongodb+srv://keremakdeniz78_db_user:2HceRvfRcr9YUc5B@cluster0.vzuvesr.mongodb.net/"
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "ornek_veriler.json"

class Database:
    def __init__(self):
        self.client = MongoClient(URI, ServerSelectionTimeoutMS = 4000)
        self.check_connection()
        self.db = self.client["arch_db"]
        self.kullanicilar = self.db["kullanicilar"]
        self.eserler = self.db["eserler"]
        self.satilan_eserler = self.db["satilan_eserler"]
        self.ziyaretciler = self.db["ziyaretciler"]
        self.sergiler = self.db["sergiler"]
        self.sanatcilar = self.db["sanatcilar"]
        self.musteriler = self.db["musteriler"]
        self.hesaplar = self.db["hesaplar"]
        self.ayarlar = self.db["ayarlar"]
        self.collection_olustur()

        #self.ornek_verileri_aktar()


    def collection_olustur(self):
        for name in ('kullanicilar', 'eserler', 'satilan_eserler', 'ziyaretciler', 'sergiler', 'sanatcilar', 'musteriler', 'hesaplar', 'ayarlar'):
            if name not in self.db.list_collection_names():
                self.db.create_collection(name)

        if self.sergiler.count_documents({}) == 0:
                '''self.sergiler.insert_many([
                    {"_id":1, "sergi_ismi":"Sergi_1", "renk":(0, 0, 0)},
                    {"_id":2, "sergi_ismi":"Sergi_2", "renk":(0, 0, 0)},
                    {"_id":3, "sergi_ismi":"Sergi_3", "renk":(0, 0, 0)},
                    {"_id":4, "sergi_ismi":"Sergi_4", "renk":(0, 0, 0)},
                    {"_id":5, "sergi_ismi":"Sergi_5", "renk":(0, 0, 0)},
                ])'''

                veri = json.loads((DATA_FILE).read_text(encoding="utf-8"))
                
                for i in ("sergiler", "sanatcilar", "eserler"):
                    belgeler = veri.get(i, [])
                    if belgeler:
                        self.db[i].insert_many(belgeler)
                    
                # Burası uygulamanın ilk kez açılması anlamına geliyor, buraya default
                # eserleri ve sergileri ekleyebilirim.

        self.kullanicilar.create_index("kullanici_adi", unique=True)


    def son_15_gun_ziyaret(self):
        baslangic = datetime.now() - timedelta(days=14)
        baslangic = baslangic.replace(hour=0, minute=0, second=0, microsecond=0)
        sonuc = self.ziyaretciler.aggregate([
            {"$match":{"tarih": {"$gte":baslangic}}},
            {"$group":{
                "_id":{"$dateToString": {"format": "%Y-%m-%d", "date": "$tarih"}},
                "ziyaretci_sayisi": {"$last": "$ziyaretci_sayisi"},
            }},
            {"$sort": {"_id": 1}}
        ])
        return {d["_id"]: d["ziyaretci_sayisi"] for d in sonuc}



    def son_15_gun_satis(self):
        baslangic = datetime.now() - timedelta(days=14)
        baslangic = baslangic.replace(hour=0, minute=0, second=0, microsecond=0)
        sonuc = self.satilan_eserler.aggregate([
            {"$match":{"tarih": {"$gte":baslangic}}},
            {"$group":{
                "_id":{"$dateToString": {"format": "%Y-%m-%d", "date": "$tarih"}},
                "adet": {"$sum":1}
            }},
            {"$sort": {"_id": 1}}
        ])
        return {d["_id"]: d["adet"] for d in sonuc}

    def ziyaretleri_getir(self):
        return self.ziyaretciler.find()

    def ziyaret_ara(self, tarih):
        return self.ziyaretciler.find_one({"tarih":tarih})

    def ziyaret_guncelle(self, tarih, ziyaretci_sayisi):
        self.ziyaretciler.update_one({"tarih":tarih}, {"$set":{"ziyaretci_sayisi": ziyaretci_sayisi}})

    def ziyaretci_ekle(self, ziyaret):
        self.ziyaretciler.insert_one(ziyaret)


    def kullanicilari_getir(self):
        return self.kullanicilar.find()

    def kullanici_ekle(self, kullanici):
        self.kullanicilar.insert_one(kullanici)

    def kullanici_kontrol(self, kullanici_adi, parola):
        return self.kullanicilar.find_one({"kullanici_adi":kullanici_adi, "parola":parola})

    def kullanici_ara(self, kullanici_adi):
        return self.kullanicilar.find_one({"kullanici_adi":kullanici_adi})

    def kullanici_id_ara(self, kullanici_id):
        return self.kullanicilar.find_one({"_id":kullanici_id})

    def satilan_eser_ekle(self, satis_belgesi):
        self.satilan_eserler.insert_one(satis_belgesi)

    def satilan_eserleri_getir(self):
        return self.satilan_eserler.find()


    def sanatci_ekle(self, sanatci):
        self.sanatcilar.insert_one(sanatci)

    def sanatci_guncelle(self, id, degerler):
        self.sanatcilar.update_one({"_id":id}, {"$set":degerler})

    def sanatci_sil(self, sanatci_id):
        self.eserler.update_many({"sanatci": sanatci_id}, {"$set": {"sanatci": None, "komisyon_orani": ""}})
        self.sanatcilar.delete_one({"_id":sanatci_id})
            
    def sanatcilari_getir(self):
        return self.sanatcilar.find()

    def sanatci_ara(self, sorgu):
        return self.sanatcilar.find_one(
            {"$or": [{"_id":sorgu}, {"sanatci_ismi":sorgu}]}
        )

    def musteri_iptal(self, eser_id):
        self.eserler.update_one({"_id": eser_id,}, {"$set": {"musteri": None}})

    def musteri_sil(self, musteri_id):
        self.eserler.update_many({"musteri": musteri_id}, {"$set": {"musteri": None, "durum": "Satışta", "fiyat": "0"}})
        self.musteriler.delete_one({"_id": musteri_id})

    def musteri_ekle(self, musteri):
        self.musteriler.insert_one(musteri)

    def musteri_guncelle (self, id, degerler):
        self.musteriler.update_one({"_id":id}, {"$set":degerler})
        

    def esere_musteri_ata(self, eser_id, musteri_id):
        self.eserler.update_one({"_id": eser_id}, {"$set":{"musteri":musteri_id}})

    def musterileri_getir(self):
        return self.musteriler.find()


    def musteri_ara(self, sorgu):
        return self.musteriler.find_one(
            {"$or": [{"_id":sorgu}, {"musteri_ismi":sorgu}]}
        )


    def sergi_ekle(self, sergi):
        self.sergiler.insert_one(sergi)

    def sergi_sil(self, sergi_id):
        self.eserler.update_many({"sergi": sergi_id}, {"$set": {"sergi": None}})
        self.sergiler.delete_one({"_id": sergi_id})

    def sergi_guncelle(self, id, degerler):
        self.sergiler.update_one({"_id": id}, {"$set":degerler})


    def esere_musteri_ata(self, eser_id, sergi_id):
        self.eserler.update_one({"_id": eser_id}, {"$set":{"musteri": sergi_id}})

    def esere_sergi_ata(self, eser_id, sergi_id):
        self.eserler.update_one({"_id": eser_id}, {"$set":{"sergi": sergi_id}})


    def sergileri_getir(self):
        return self.sergiler.find()


    def sergi_ara(self, sorgu):
        return self.sergiler.find_one(
            {"$or": [{"_id":sorgu}, {"sergi_ismi":sorgu}]}
        )


    def komisyon_orani_iptal(self, eser_id):
        self.eserler.update_one({"_id": eser_id,}, {"$set": {"komisyon_orani": ""}})
    

    def eser_ara(self, sorgu, secim):
        filtre = {}
        if secim == "Sergiler":
            filtre["sergi"] = {"$ne": None}
        if sorgu != "":
            filtre["eser_ismi"] = {"$regex": sorgu}
        print(secim, sorgu)
        print(filtre)
        return list(self.eserler.find(filtre))
            

    def eser_bul(self,eser_id):
        return self.eserler.find_one({"_id":eser_id})


    def eser_sil(self, eser_id):
        self.eserler.delete_one({"_id":eser_id})


    def varsayilan_eser_fiyat_komisyon(self, eser_id):
        self.eserler.update_one({"_id": eser_id}, {"$set": {"fiyat": "0", "komisyon_orani": "0"}})

    def eser_komisyon_iptal(self, eser_id):
        self.eserler.update_one({"_id": eser_id}, {"$set": {"komisyon_orani": ""}})

    def eser_fiyat_iptal(self, eser_id):
        self.eserler.update_one({"_id": eser_id}, {"$set": {"fiyat": ""}})

    def eser_rezerve_iptal(self, eser_id, yeni_durum):
        self.eserler.update_one({"_id": eser_id,}, {"$set": {"durum": yeni_durum}})

    def eser_rezerve_et(self, eser_id):
        self.eserler.update_one({"_id": eser_id}, {"$set":{"durum": "Rezerve"}})   

    def eser_sat(self, eser_id):
        self.eserler.update_one({"_id": eser_id}, {"$set":{"durum": "Satildi"}})

    def musteri_rezerve_eserleri_getir(self, musteri_id):
        return [e.get("eser_ismi") for e in self.eserler.find({"musteri":musteri_id, "durum":"Rezerve"}, {"eser_ismi":1, "_id":0})]       
    def musteri_satin_eserleri_getir(self, musteri_id):
        return [e.get("eser_ismi") for e in self.satilan_eserler.find({"musteri":musteri_id, "durum":"Satıldı"}, {"eser_ismi":1, "_id":0})]


    def sanatci_eserleri_getir(self, sanatci_id):
        return [e.get("eser_ismi") for e in self.eserler.find({"sanatci":sanatci_id}, {"eser_ismi":1, "_id":0})]
    
    def sergideki_eserleri_getir(self, sergi_id):
        return [e.get("eser_ismi") for e in self.eserler.find({"sergi":sergi_id}, {"eser_ismi":1, "_id":0})]

    def sergilerdeki_eserleri_getir(self):
        return self.eserler.find({"sergi": {"$ne": None}})

    def eserleri_getir(self):
        return list(self.db.eserler.find({"durum": {"$ne": "Satildi"}}).sort("sergi"))

    def eser_ekle(self, eser):
        self.db.eserler.insert_one(eser)


    def check_connection(self):
        self.client.admin.command("ping")