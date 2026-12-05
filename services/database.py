from pymongo import MongoClient

URI = "mongodb+srv://keremakdeniz78_db_user:2HceRvfRcr9YUc5B@cluster0.vzuvesr.mongodb.net/"

client = MongoClient(URI, ServerSelectionTimeoutMS = 4000)
db = client["arch_db"]
eserler = db["eserler"]


class Database:
    pass

def check_connection():
    client.admin.command("ping")
    #eserler.create_index("", unique=True)