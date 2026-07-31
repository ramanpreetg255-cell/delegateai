from pymongo import MongoClient
from config import MONGODB_URI, DB_NAME
from datetime import datetime, timedelta
import json

class DBHelper:
    def __init__(self):
        self.client = MongoClient(MONGODB_URI)
        self.db = self.client[DB_NAME]
        self.collection = None
    
    def select_collection(self, collection_name):
        self.collection = self.db[collection_name]
        return self.collection
    
    def save(self, data):
        if isinstance(data, list):
            return self.collection.insert_many(data)
        return self.collection.insert_one(data)
    
    def find(self, query=None):
        if query is None:
            query = {}
        return self.collection.find(query)
    
    def find_one(self, query):
        return self.collection.find_one(query)
    
    def update_one(self, query, update):
        return self.collection.update_one(query, update)
    
    def delete_one(self, query):
        return self.collection.delete_one(query)
    
    def count_documents(self, query=None):
        if query is None:
            query = {}
        return self.collection.count_documents(query)
    
    def aggregate(self, pipeline):
        return self.collection.aggregate(pipeline)

# DB Initialization
db_helper = DBHelper()
tasks_collection = db_helper.select_collection('tasks')
contacts_collection = db_helper.select_collection('contacts')

# Save contacts from JSON
def save_contacts():
    with open('contacts.json', 'r') as file:
        data = json.load(file)
        contacts = data.get('contacts', [])
        
        # Clear existing contacts
        contacts_collection.delete_many({})
        
        # Insert new contacts
        if contacts:
            contacts_collection.insert_many(contacts)
            return f"Added {len(contacts)} contacts"
    return "No contacts found"

# Task CRUD Operations
def create_task(task_data):
    task_data['status'] = 'pending'
    task_data['created_at'] = datetime.now()
    task_data['updated_at'] = datetime.now()
    result = tasks_collection.insert_one(task_data)
    return result.inserted_id

def get_tasks(filters=None):
    if filters is None:
        filters = {}
    return list(tasks_collection.find(filters))

def get_task_by_id(task_id):
    from bson import ObjectId
    return tasks_collection.find_one({'_id': ObjectId(task_id)})

def update_task(task_id, update_data):
    from bson import ObjectId
    update_data['updated_at'] = datetime.now()
    return tasks_collection.update_one(
        {'_id': ObjectId(task_id)},
        {'$set': update_data}
    )

def delete_task(task_id):
    from bson import ObjectId
    return tasks_collection.delete_one({'_id': ObjectId(task_id)})

def get_tasks_by_date(date_filter):
    """Get tasks with date filters"""
    query = {}
    
    if date_filter == 'today':
        start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        end = datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999)
        query['created_at'] = {'$gte': start, '$lte': end}
    
    elif date_filter == 'yesterday':
        yesterday = datetime.now() - timedelta(days=1)
        start = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
        end = yesterday.replace(hour=23, minute=59, second=59, microsecond=999999)
        query['created_at'] = {'$gte': start, '$lte': end}
    
    elif date_filter == 'last_week':
        week_ago = datetime.now() - timedelta(days=7)
        query['created_at'] = {'$gte': week_ago}
    
    elif date_filter == 'last_month':
        month_ago = datetime.now() - timedelta(days=30)
        query['created_at'] = {'$gte': month_ago}
    
    return list(tasks_collection.find(query))

def get_task_statistics():
    """Get various statistics about tasks"""
    stats = {}
    
    # Total tasks
    stats['total_tasks'] = tasks_collection.count_documents({})
    
    # Tasks by status
    stats['pending'] = tasks_collection.count_documents({'status': 'pending'})
    stats['calling'] = tasks_collection.count_documents({'status': 'calling'})
    stats['completed'] = tasks_collection.count_documents({'status': 'completed'})
    stats['failed'] = tasks_collection.count_documents({'status': 'failed'})
    
    # Tasks by action
    stats['calls'] = tasks_collection.count_documents({'action': 'call'})
    stats['emails'] = tasks_collection.count_documents({'action': 'email'})
    stats['messages'] = tasks_collection.count_documents({'action': 'message'})
    stats['others'] = tasks_collection.count_documents({'action': 'other'})
    
    # Today's tasks
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999)
    stats['today_tasks'] = tasks_collection.count_documents({
        'created_at': {'$gte': today_start, '$lte': today_end}
    })
    
    # Calls today
    stats['today_calls'] = tasks_collection.count_documents({
        'action': 'call',
        'created_at': {'$gte': today_start, '$lte': today_end}
    })
    
    # Calls in execution (calling status)
    stats['calls_in_execution'] = tasks_collection.count_documents({
        'action': 'call',
        'status': 'calling'
    })
    
    # Failed calls
    stats['failed_calls'] = tasks_collection.count_documents({
        'action': 'call',
        'status': 'failed'
    })
    
    # Total contacts
    stats['total_contacts'] = contacts_collection.count_documents({})
    
    return stats


    



               