import os

from pymongo import MongoClient

def get_db_handle():
    client = MongoClient(os.getenv("MONGO_URL"))
    db_handle = client['jakadb']
    return db_handle, client


# Cara Pakai (https://www.mongodb.com/resources/products/compatibilities/mongodb-and-django)
# Panggil get_db_handle() di views.py
# Data harus dalam bentuk dictionary
# Contoh:
# node = {
#  "id": "",
#  "type": "",
#  "label": "",
#  "position_x": 0.0,
#  "position_y": 0.0,
# }
#
# Cara Panggil:
# db_handle, client = get_db_handle()
# collection = db_handle["node"]
# collection.insert(node)
