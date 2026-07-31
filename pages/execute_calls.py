import streamlit as st
from calleragent import execute_pending_calls, fetch_conversation_status
from database import tasks_collection, get_task_statistics
import time

# function to execute calls
def page_calls():
    st.title(" Call Management")
    
    # Stats row
    st.subheader(" Call Statistics")
    stats = get_task_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Calls", stats['calls'])
    with col2:
        st.metric(" Pending Calls", stats['calling'])
    with col3:
        st.metric(" Completed Calls", stats['completed'])
    with col4:
        st.metric("Failed Calls", stats['failed_calls'])
    
    st.divider()
    
    # Auto-refresh status
    st.subheader("Auto Status Updates")
    status_placeholder = st.empty()
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button(" Manual Call Execution"):
            with st.spinner("Executing pending calls..."):
                result = execute_pending_calls()
                for line in result:
                    st.info(line)
    
    with col2:
        if st.button(" Refresh Status"):
            with st.spinner("Checking conversation status..."):
                result = fetch_conversation_status()
                for line in result:
                    st.info(line)
    
    st.divider()
    
    # Task Board
    st.subheader("Task Board")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "pending", "calling", "completed", "failed"]
        )
    with col2:
        action_filter = st.selectbox(
            "Filter by Action",
            ["All", "call", "email", "message", "other"]
        )
    with col3:
        search_term = st.text_input("Search Tasks", placeholder="Enter title or name...")
    
    # Build query
    query = {}
    if status_filter != "All":
        query['status'] = status_filter
    if action_filter != "All":
        query['action'] = action_filter
    if search_term:
        query['$or'] = [
            {'title': {'$regex': search_term, '$options': 'i'}},
            {'name': {'$regex': search_term, '$options': 'i'}}
        ]
    
    # Display tasks
    tasks = list(tasks_collection.find(query).sort('created_at', -1))
    
    if tasks:
        for task in tasks:
            # Status color coding
            status_colors = {
                'pending': '🟡',
                'calling': '🔵',
                'completed': '🟢',
                'failed': '🔴'
            }
            status_icon = status_colors.get(task.get('status', ''), '⚪')
            
            with st.expander(f"{status_icon} {task.get('title', 'Untitled')} - {task.get('status', 'unknown')}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Action:** {task.get('action', 'N/A')}")
                    st.write(f"**Contact:** {task.get('name', 'N/A')}")
                with col2:
                    if 'created_at' in task:
                        st.write(f"**Created:** {task['created_at'].strftime('%Y-%m-%d %H:%M')}")
                    if 'called_at' in task:
                        st.write(f"**Called:** {task['called_at'].strftime('%Y-%m-%d %H:%M')}")
                
                st.write(f"**Description:** {task.get('description', 'No description')}")
                
                if 'error' in task:
                    st.error(f"Error: {task['error']}")
    else:
        st.info("No tasks found matching your criteria")