from xmlrpc import client
from pymongo import MongoClient
import os

def get_db_handle():
    client = MongoClient(os.getenv("MONGO_URL"))
    db_handle = client['jakadb']
    return db_handle

def get_mongo_db():
    client = MongoClient(os.getenv("MONGO_URL"))
    db_handle = client['jakadb']
    return db_handle

def count_projects():
    db = get_db_handle()
    return db.projects.count_documents({})

def group_projects_by_status():
    db = get_db_handle()
    pipeline = [
        {"$group": {"_id": "$status", "count": {"$sum": 1}}}
    ]
    return list(db.projects.aggregate(pipeline))