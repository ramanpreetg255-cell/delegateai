import datetime
from database import tasks_collection, contacts_collection
from config import elevenlabs_client, ELEVENLABS_AGENT_ID, ELEVENLABS_PHONE_NUMBER_ID

import time
import threading

def execute_pending_calls():
    result = []
    
    for task in tasks_collection.find(
        {
            'status': 'pending', 
            'action': 'call'
        }
    ):
        print('task:', task)
        contact = contacts_collection.find_one({'name': task['name'].lower()})
        
        if not contact:
            tasks_collection.update_one(
                {'_id': task['_id']},
                {'$set': {'status': 'failed', 'error': 'contact not found'}}
            )
            result.append(f" Call Failed for {task['title']}. Contact Not Found: {task['name']}")
        else:
            try:
                response = elevenlabs_client.conversational_ai.twilio.outbound_call(
                    agent_id=ELEVENLABS_AGENT_ID,
                    agent_phone_number_id=ELEVENLABS_PHONE_NUMBER_ID,
                    to_number=contact['phone'],
                    conversation_initiation_client_data={
                        'dynamic_variables': {
                            'contact_name': task['name'],
                            'task_summary': task['description'],
                        }
                    }
                )
                
                tasks_collection.update_one(
                    {'_id': task['_id']},
                    {
                        '$set': {
                            'status': 'calling', 
                            'called_at': datetime.datetime.now(),
                            'conversation_id': response.conversation_id
                        }
                    }
                )
                
                result.append(f"Call Placed for {task['title']} to {task['name']}")
            except Exception as e:
                tasks_collection.update_one(
                    {'_id': task['_id']},
                    {'$set': {'status': 'failed', 'error': str(e)}}
                )
                result.append(f" Call Failed for {task['title']}. Error: {str(e)}")
    
    return result if result else [" No Pending Calls"]

def fetch_conversation_status():
    result = []
    
    for task in tasks_collection.find({'status': 'calling'}):
        print('task:', task)
        
        try:
            conversation = elevenlabs_client.conversational_ai.conversations.get(
                conversation_id=task['conversation_id']
            )
            
            if conversation.status == 'done':
                tasks_collection.update_one(
                    {'_id': task['_id']},
                    {'$set': {'status': 'completed'}}
                )
                result.append(f" Task Completed: {task['title']} - Called {task['name']}")
            else:
                tasks_collection.update_one(
                    {'_id': task['_id']},
                    {'$set': {'status': 'pending'}}
                )
                result.append(f"Task Still in Progress: {task['title']}")
        except Exception as e:
            tasks_collection.update_one(
                {'_id': task['_id']},
                {'$set': {'status': 'failed', 'error': str(e)}}
            )
            result.append(f" Error checking conversation for {task['title']}: {str(e)}")
    
    # Add completed tasks to results
    completed_tasks = tasks_collection.find({'status': 'completed'})
    for task in completed_tasks:
        if 'called_at' in task:
            result.append(f"Task Completed: {task['title']} - {task['description']} - Called {task['name']} at {task['called_at']}")
    
    return result if result else ["No conversations in progress"]

# Auto-execution scheduler
def schedule_calls():
    print(" Auto-call scheduler started...")
    while True:
        now = datetime.datetime.now()
        # Run every minute between 9 AM and 9 PM
        if 9 <= now.hour <= 21:
            print(f"Running scheduled calls at {now.strftime('%H:%M')}")
            result = execute_pending_calls()
            for line in result:
                print(line)
            time.sleep(60)  # Wait 1 minute
        else:
            time.sleep(300)  # Wait 5 minutes during off-hours

# Start the scheduler in a background thread
def start_scheduler():
    scheduler_thread = threading.Thread(target=schedule_calls, daemon=True)
    scheduler_thread.start()
    print("Call scheduler started in background")