import streamlit as st
from database import get_task_statistics, tasks_collection, contacts_collection
import pandas as pd
from datetime import datetime

# function to display dashboard
def page_dashboard():
    st.title(' Dashboard')
    st.markdown("*Real-time overview of your task delegation system*")
    
    # Auto-refresh
    if 'last_refresh' not in st.session_state:
        st.session_state.last_refresh = datetime.now()
    
    # Get fresh statistics
    stats = get_task_statistics()
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            " Total Tasks",
            stats['total_tasks'],
            delta=f"+{stats['today_tasks']} today"
        )
    with col2:
        st.metric(
            " Pending Tasks",
            stats['pending'],
            delta=f"{stats['calling']} in progress"
        )
    with col3:
        st.metric(
            "Completed",
            stats['completed'],
            delta=f"Failed: {stats['failed']}"
        )
    with col4:
        st.metric(
            " Contacts",
            stats['total_contacts']
        )
    
    st.divider()
    
    # Second row of metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            " Total Calls",
            stats['calls']
        )
    with col2:
        st.metric(
            "Today's Calls",
            stats['today_calls']
        )
    with col3:
        st.metric(
            "Calls in Execution",
            stats['calls_in_execution']
        )
    with col4:
        st.metric(
            "Failed Calls",
            stats['failed_calls']
        )
    
    st.divider()
    
    # Recent Tasks
    st.subheader(" Recent Tasks")
    recent_tasks = list(tasks_collection.find().sort('created_at', -1).limit(10))
    
    if recent_tasks:
        # Create DataFrame for better display
        data = []
        for task in recent_tasks:
            data.append({
                'Title': task.get('title', 'N/A'),
                'Action': task.get('action', 'N/A'),
                'Contact': task.get('name', 'N/A'),
                'Status': task.get('status', 'N/A'),
                'Created': task.get('created_at', datetime.now()).strftime('%Y-%m-%d %H:%M')
            })
        
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No tasks found")
    
    st.divider()
    
    # Activity Feed
    st.subheader(" Activity Feed")
    
    # Show recent status changes
    completed_tasks = list(tasks_collection.find({'status': 'completed'}).sort('updated_at', -1).limit(5))
    failed_tasks = list(tasks_collection.find({'status': 'failed'}).sort('updated_at', -1).limit(5))
    
    if completed_tasks:
        for task in completed_tasks:
            st.success(f" Task completed: {task.get('title', 'N/A')} - Called {task.get('name', 'N/A')}")
    
    if failed_tasks:
        for task in failed_tasks:
            st.error(f" Task failed: {task.get('title', 'N/A')} - Error: {task.get('error', 'Unknown error')}")
    
    if not completed_tasks and not failed_tasks:
        st.info("No recent activity")
    
    # Last update time
    st.divider()
    st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Auto-refresh button
    if st.button("Refresh Dashboard"):
        st.rerun()