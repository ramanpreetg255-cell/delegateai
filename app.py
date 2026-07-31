# Application File
import streamlit as st
from database import save_contacts
from pages.save_tasks import page_tasks
from pages.execute_calls import page_calls
from pages.dashboard import page_dashboard
from calleragent import start_scheduler

def main():
    # Save contacts in the database
    # save_contacts()
    
    # Start the auto-call scheduler
    # Uncomment the line below when ready to use
    # start_scheduler()
    
    # Custom CSS for modern UI
    st.set_page_config(
        page_title='Agentic AI - Task Delegation',
       
        layout='wide'
    )
    
    # Apply custom CSS
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .main {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 20px;
            margin: 20px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
            backdrop-filter: blur(10px);
        }
        .stButton>button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 25px;
            padding: 10px 25px;
            font-weight: 600;
            transition: all 0.3s ease;
        }
        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        .css-1d391kg {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 15px;
        }
        .stChatInput {
            border-radius: 25px;
        }
        .css-1cpxqw2 {
            background: rgba(255,255,255,0.1);
            border-radius: 15px;
        }
        .element-container {
            background: rgba(255,255,255,0.05);
            border-radius: 15px;
            padding: 10px;
        }
        </style>
    """, unsafe_allow_html=True)
    
    pg = st.navigation(
        [
            st.Page(page_tasks, title=' Agentic Chat'),
            st.Page(page_calls, title=' Call Management'),
            st.Page(page_dashboard, title=' Dashboard')
        ]
    )
    
    pg.run()

if __name__ == '__main__':
    main()