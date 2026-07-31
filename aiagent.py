from database import DBHelper, tasks_collection, contacts_collection, get_tasks, get_task_statistics, get_tasks_by_date
from config import openai_client
import datetime
import json
from bson import ObjectId

# DB Initialization
db_helper = DBHelper()
db_helper.select_collection(collection_name='tasks')

# Save the Task in MongoDB
def save_task(task):
    task['status'] = 'pending'
    task['created_at'] = datetime.datetime.now()
    db_helper.save(task)
    
    result = f""" Task saved successfully as **pending** 

**Action**: {task['action']} 
**Title**: {task['title']} 
**Contact Name**: {task['name']} 
**Description**: {task['description']}"""
    
    return result

# List tasks with filters
def list_tasks(filters=None):
    tasks = get_tasks(filters)
    if not tasks:
        return "No tasks found matching your criteria."
    
    result = "**Tasks Found:**\n\n"
    for task in tasks:
        result += f"• **{task.get('title', 'Untitled')}** - Status: {task.get('status', 'unknown')} | Action: {task.get('action', 'unknown')} | Contact: {task.get('name', 'N/A')}\n"
        if task.get('description'):
            result += f"  {task['description']}\n"
        result += "\n"
    
    return result

# Update task
def update_task(task_id, update_data):
    from bson import ObjectId
    task = tasks_collection.find_one({'_id': ObjectId(task_id)})
    if not task:
        return "Task not found."
    
    update_data['updated_at'] = datetime.datetime.now()
    tasks_collection.update_one(
        {'_id': ObjectId(task_id)},
        {'$set': update_data}
    )
    
    return f"Task '{task.get('title', 'Untitled')}' updated successfully."

# Delete task
def delete_task(task_id):
    from bson import ObjectId
    task = tasks_collection.find_one({'_id': ObjectId(task_id)})
    if not task:
        return "Task not found."
    
    tasks_collection.delete_one({'_id': ObjectId(task_id)})
    return f"Task '{task.get('title', 'Untitled')}' deleted successfully."

# Get statistics
def get_statistics():
    stats = get_task_statistics()
    result = f"""**Dashboard Statistics**

 **Tasks Overview:**
• Total Tasks: {stats['total_tasks']}
• Pending: {stats['pending']}
• In Progress: {stats['calling']}
• Completed: {stats['completed']}
• Failed: {stats['failed']}

 **Calls:**
• Today's Calls: {stats['today_calls']}
• Calls in Execution: {stats['calls_in_execution']}
• Failed Calls: {stats['failed_calls']}

 **Contacts:**
• Total Contacts: {stats['total_contacts']}"""
    
    return result

# Get tasks by date
def get_tasks_by_date_filter(date_filter):
    tasks = get_tasks_by_date(date_filter)
    if not tasks:
        return f"No tasks found for {date_filter}."
    
    result = f" **Tasks for {date_filter.replace('_', ' ').title()}:**\n\n"
    for task in tasks:
        created_at = task.get('created_at', datetime.datetime.now())
        if isinstance(created_at, datetime.datetime):
            created_at = created_at.strftime('%Y-%m-%d %H:%M')
        result += f"• **{task.get('title', 'Untitled')}** - Status: {task.get('status', 'unknown')} | Created: {created_at}\n"
    
    return result

# Tools definition
tools = [
    {
        "type": "function",
        "name": "save_task",
        "description": "Save the task in MongoDB Atlas which a user will write",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Title of the Task",
                },
                "description": {
                    "type": "string",
                    "description": "Description of the Task",
                },
                "name": {
                    "type": "string",
                    "description": "Name of the contact person",
                },                
                "action": {
                    "type": "string",
                    "enum": ["call", "email", "message", "other"],
                    "description": "Action of the Task can be call, message or email",
                }
            },
            "required": ["title", "description", "action"],
        },
    },
    {
        "type": "function",
        "name": "list_tasks",
        "description": "List all tasks with optional filters like status, action, etc.",
        "parameters": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "enum": ["pending", "calling", "completed", "failed"],
                    "description": "Filter tasks by status",
                },
                "action": {
                    "type": "string",
                    "enum": ["call", "email", "message", "other"],
                    "description": "Filter tasks by action",
                }
            },
        },
    },
    {
        "type": "function",
        "name": "get_statistics",
        "description": "Get statistics about tasks, calls, and contacts",
        "parameters": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "type": "function",
        "name": "get_tasks_by_date_filter",
        "description": "Get tasks filtered by date",
        "parameters": {
            "type": "object",
            "properties": {
                "date_filter": {
                    "type": "string",
                    "enum": ["today", "yesterday", "last_week", "last_month"],
                    "description": "Date filter for tasks",
                }
            },
            "required": ["date_filter"],
        },
    },
]

def agentic_save(input_list):
    # Prompt the model with tools defined
    response = openai_client.responses.create(
        model="gpt-4o-mini",
        tools=tools,
        input=input_list,
    )  

    llm_output = response.model_dump_json(indent=2)
    print("LLM Output:", llm_output)
    llm_output = json.loads(llm_output)
    
    if llm_output['output'] and len(llm_output['output']) > 0:
        output_item = llm_output['output'][0]
        output_type = output_item.get('type', '')
        
        result = 'Sorry, I cannot process your request. Please try again.'
        
        if output_type == 'function_call':
            function_name = output_item.get('name', '')
            arguments = json.loads(output_item.get('arguments', '{}'))
            
            print(f"Function called: {function_name}")
            print(f"Arguments: {arguments}")
            
            if function_name == 'save_task':
                arguments['user_original_text'] = input_list[0]['content']
                result = save_task(arguments)
            elif function_name == 'list_tasks':
                result = list_tasks(arguments if arguments else None)
            elif function_name == 'get_statistics':
                result = get_statistics()
            elif function_name == 'get_tasks_by_date_filter':
                result = get_tasks_by_date_filter(arguments.get('date_filter', 'today'))
            else:
                result = f" Function '{function_name}' is not yet implemented."
        else:
            # Handle case where model might return a direct response
            if 'message' in output_item and 'content' in output_item['message']:
                result = output_item['message']['content']
            else:
                result = "I understand you want to interact with tasks. Please try asking for a specific action like 'save a task' or 'list all tasks'."
        
        return result
    
    return " No response from AI. Please try again."