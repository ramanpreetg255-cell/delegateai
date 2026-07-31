import streamlit as st
import time
from aiagent import agentic_save
from database import tasks_collection, get_task_statistics, contacts_collection

# function to create Save Tasks UI
def page_tasks():
    st.title("🤖 Agentic AI Assistant")
    st.markdown("*Your intelligent task delegation companion*")
    
    # Quick stats in sidebar
    with st.sidebar:
        st.header(" Quick Stats")
        stats = get_task_statistics()
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Tasks", stats['total_tasks'])
            st.metric("Pending", stats['pending'])
            st.metric("Completed", stats['completed'])
        with col2:
            st.metric("Failed", stats['failed'])
            st.metric("Contacts", stats['total_contacts'])
            st.metric("Today's Tasks", stats['today_tasks'])
        
        st.divider()
        st.markdown("###  Quick Actions")
        if st.button(" Show All Tasks"):
            st.session_state.messages.append({
                'role': 'user',
                'content': 'Show me all tasks'
            })
        if st.button(" Show Statistics"):
            st.session_state.messages.append({
                'role': 'user',
                'content': 'Show me statistics'
            })
        if st.button(" Today's Tasks"):
            st.session_state.messages.append({
                'role': 'user',
                'content': 'Show me today\'s tasks'
            })
    
    # Main chat interface
    if 'messages' not in st.session_state:
        st.session_state.messages = []
        
        # Welcome message
        st.session_state.messages.append({
            'role': 'assistant',
            'content': """ Welcome to Agentic AI Assistant!

I can help you manage your tasks efficiently. Here's what I can do:

 **Create Tasks** - "Create a call task for John about the project deadline"
 **List Tasks** - "Show me all pending tasks"
 **Get Statistics** - "How many tasks are completed today?"
 **Filter by Date** - "Show me tasks from yesterday"
 **Manage Calls** - "How many calls are in progress?"

Just type your request below and I'll help you out! """
        })

    # Display all messages
    for message in st.session_state.messages:
        with st.chat_message(message['role']):
            st.markdown(message['content'])

    # Chat input
    user_input = st.chat_input('Type your task or query here...')

    if user_input:
        # Add user message
        message = {
            'role': 'user',
            'content': user_input
        }
        st.session_state.messages.append(message)
        
        with st.chat_message(message['role']):
            st.markdown(message['content'])

        # Process with AI agent
        input_list = [{"role": "user", "content": user_input}]
        result = agentic_save(input_list=input_list)
        
        # Add assistant response
        message = {
            'role': 'assistant',
            'content': result
        }
        st.session_state.messages.append(message)

        with st.chat_message(message['role']):
            typing_placeholder = st.empty()
            typing_text = ''
            for character in message['content']:
                typing_text += character
                typing_placeholder.markdown(typing_text)
                time.sleep(0.01)
        
        # Force rerun to update UI
        st.rerun()