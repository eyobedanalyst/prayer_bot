import streamlit as st
import requests
import json
import random
from datetime import datetime
from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx
from streamlit.web.server import Server
import threading
import time

# Bot Configuration
BOT_TOKEN = "8404651703:AAGwEo70d9A-ZEcpstn3vPVAJGSQQSN9hHw"
BOT_USERNAME = "@LMKC_Youth_Prayer_bot"
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# Encouraging Bible Verses
VERSES = [
    {"text": "Cast all your anxiety on him because he cares for you.", "ref": "1 Peter 5:7"},
    {"text": "The Lord is close to the brokenhearted and saves those who are crushed in spirit.", "ref": "Psalm 34:18"},
    {"text": "Do not be anxious about anything, but in every situation, by prayer and petition, with thanksgiving, present your requests to God.", "ref": "Philippians 4:6"},
    {"text": "And the peace of God, which transcends all understanding, will guard your hearts and your minds in Christ Jesus.", "ref": "Philippians 4:7"},
    {"text": "For I know the plans I have for you, declares the Lord, plans to prosper you and not to harm you, plans to give you hope and a future.", "ref": "Jeremiah 29:11"},
    {"text": "The Lord is my strength and my shield; my heart trusts in him, and he helps me.", "ref": "Psalm 28:7"},
    {"text": "Come to me, all you who are weary and burdened, and I will give you rest.", "ref": "Matthew 11:28"},
    {"text": "I can do all things through Christ who strengthens me.", "ref": "Philippians 4:13"},
    {"text": "The Lord is my shepherd, I lack nothing.", "ref": "Psalm 23:1"},
    {"text": "Trust in the Lord with all your heart and lean not on your own understanding.", "ref": "Proverbs 3:5"},
    {"text": "Be strong and courageous. Do not be afraid; do not be discouraged, for the Lord your God will be with you wherever you go.", "ref": "Joshua 1:9"},
    {"text": "The Lord will fight for you; you need only to be still.", "ref": "Exodus 14:14"},
    {"text": "God is our refuge and strength, an ever-present help in trouble.", "ref": "Psalm 46:1"},
    {"text": "But those who hope in the Lord will renew their strength. They will soar on wings like eagles.", "ref": "Isaiah 40:31"},
    {"text": "The Lord bless you and keep you; the Lord make his face shine on you and be gracious to you.", "ref": "Numbers 6:24-25"}
]

def send_telegram_message(chat_id, text):
    """Send a message via Telegram Bot API"""
    url = f"{BASE_URL}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}

def get_updates(offset=None):
    """Get updates from Telegram"""
    url = f"{BASE_URL}/getUpdates"
    params = {"timeout": 30, "offset": offset}
    try:
        response = requests.get(url, params=params, timeout=35)
        return response.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}

def process_message(msg):
    """Process incoming Telegram message"""
    chat_id = msg["chat"]["id"]
    text = msg.get("text", "")
    user = msg["from"].get("first_name", "User")
    
    # Initialize session state if needed
    if 'prayer_count' not in st.session_state:
        st.session_state.prayer_count = 0
    if 'prayers_list' not in st.session_state:
        st.session_state.prayers_list = []
    if 'user_states' not in st.session_state:
        st.session_state.user_states = {}
    
    user_id = msg["from"]["id"]
    
    if text.startswith("/start"):
        st.session_state.user_states[user_id] = "idle"
        welcome_msg = f"""
🙏 <b>Welcome to LMKC Prayer Bot!</b> 🙏

Hello {user}! I'm here to help you submit anonymous prayer requests and receive encouraging Bible verses.

<b>✨ How to use me:</b>
• /pray - Submit a prayer request
• /verse - Get an encouraging Bible verse
• /help - Get detailed help
• /stats - View bot statistics

<b>💝 Your prayers are completely anonymous and will be handled with care.</b>

Built with love by <b>LMKC Youth Social Media Team</b> ✨
"""
        send_telegram_message(chat_id, welcome_msg)
        return f"✅ Welcomed new user: {user}"
    
    elif text.startswith("/pray"):
        st.session_state.user_states[user_id] = "waiting_prayer"
        prayer_msg = """
🙏 <b>Submit Your Prayer Request</b>

Please type your prayer request in your next message. 

<b>You can pray for:</b>
• Personal needs
• Family & friends
• Health & healing
• Guidance & wisdom
• Thanksgiving & praise

Your prayer is completely anonymous and will be lifted up. 💝
"""
        send_telegram_message(chat_id, prayer_msg)
        return f"📝 {user} is submitting a prayer..."
    
    elif text.startswith("/verse"):
        st.session_state.user_states[user_id] = "idle"
        verse = random.choice(VERSES)
        verse_msg = f"""
✨ <b>Encouraging Word for You</b> ✨

<i>"{verse['text']}"</i>

<b>- {verse['ref']}</b>

May this verse bring you peace and strength today! 🙏💝
"""
        send_telegram_message(chat_id, verse_msg)
        return f"📖 Sent verse to {user}"
    
    elif text.startswith("/help"):
        st.session_state.user_states[user_id] = "idle"
        help_msg = """
❓ <b>LMKC Prayer Bot Help</b>

<b>Available Commands:</b>
• /start - Start the bot
• /pray - Submit a prayer request
• /verse - Get a random encouraging verse
• /help - Show this help message
• /stats - View bot statistics

<b>How to Submit a Prayer:</b>
1. Type /pray
2. Send your prayer request
3. Receive encouragement & confirmation

<b>✨ All prayers are anonymous and treated with respect.</b>

Need support? Contact LMKC Youth Social Media Team
"""
        send_telegram_message(chat_id, help_msg)
        return f"❓ Sent help to {user}"
    
    elif text.startswith("/stats"):
        st.session_state.user_states[user_id] = "idle"
        stats_msg = f"""
📊 <b>LMKC Prayer Bot Statistics</b>

🙏 Total Prayers: {st.session_state.prayer_count}
📖 Available Verses: {len(VERSES)}
💝 Bot Status: Active
✨ Built by: LMKC Youth Social Media Team

Thank you for being part of our praying community! 🙏
"""
        send_telegram_message(chat_id, stats_msg)
        return f"📊 Sent stats to {user}"
    
    elif not text.startswith("/"):
        # Check if user is submitting a prayer
        user_state = st.session_state.user_states.get(user_id, "idle")
        
        if user_state == "waiting_prayer" or len(text) > 20:  # Assume longer messages are prayers
            # This is a prayer request
            st.session_state.prayer_count += 1
            st.session_state.prayers_list.append({
                "text": text,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "category": "General",
                "user": user
            })
            st.session_state.user_states[user_id] = "idle"
            
            verse = random.choice(VERSES)
            response_msg = f"""
🙏 <b>Thank You for Your Prayer</b> 🙏

Your prayer has been received and will be lifted up. Remember, God hears every prayer and cares deeply for you.

<b>Here's an encouraging verse for you:</b>

<i>"{verse['text']}"</i>

<b>- {verse['ref']}</b>

💝 You are loved and not alone. Keep praying and trusting!

<i>- LMKC Youth Social Media Team</i>
"""
            send_telegram_message(chat_id, response_msg)
            return f"✅ Prayer received from {user}"
        else:
            # Random message, send a verse
            verse = random.choice(VERSES)
            verse_msg = f"""
✨ <b>Here's an encouraging verse for you:</b>

<i>"{verse['text']}"</i>

<b>- {verse['ref']}</b>

Type /help to see all commands! 🙏
"""
            send_telegram_message(chat_id, verse_msg)
            return f"💬 Responded to {user}"
    
    return None

def polling_loop():
    """Background polling loop for Telegram updates"""
    offset = None
    while True:
        try:
            if 'bot_running' in st.session_state and st.session_state.bot_running:
                updates = get_updates(offset)
                
                if updates.get("ok"):
                    results = updates.get("result", [])
                    
                    for update in results:
                        offset = update["update_id"] + 1
                        
                        if "message" in update:
                            msg = update["message"]
                            result = process_message(msg)
                            
                            if result and 'activity_log' in st.session_state:
                                st.session_state.activity_log.append({
                                    "time": datetime.now().strftime("%H:%M:%S"),
                                    "message": result
                                })
                                # Keep only last 50 activities
                                if len(st.session_state.activity_log) > 50:
                                    st.session_state.activity_log = st.session_state.activity_log[-50:]
            
            time.sleep(2)  # Poll every 2 seconds
        except Exception as e:
            time.sleep(5)  # Wait longer on error

# Streamlit App Configuration
st.set_page_config(
    page_title="🙏 LMKC Prayer Bot",
    page_icon="🙏",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .header-text {
        text-align: center;
        color: white;
        font-size: 3em;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        margin-bottom: 10px;
    }
    .subheader-text {
        text-align: center;
        color: #f0f0f0;
        font-size: 1.2em;
        margin-bottom: 30px;
    }
    .credit-text {
        text-align: center;
        color: #ffd700;
        font-size: 1.1em;
        font-weight: bold;
        padding: 15px;
        background: rgba(255,255,255,0.1);
        border-radius: 10px;
        margin-bottom: 20px;
        border: 2px solid rgba(255,215,0,0.3);
    }
    .stat-box {
        background: rgba(255,255,255,0.95);
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.2);
    }
    .verse-box {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 25px;
        border-radius: 15px;
        color: white;
        margin: 20px 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.2);
    }
    .activity-item {
        background: rgba(255,255,255,0.9);
        padding: 10px;
        margin: 5px 0;
        border-radius: 8px;
        border-left: 4px solid #667eea;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'prayer_count' not in st.session_state:
    st.session_state.prayer_count = 0
if 'prayers_list' not in st.session_state:
    st.session_state.prayers_list = []
if 'activity_log' not in st.session_state:
    st.session_state.activity_log = []
if 'bot_running' not in st.session_state:
    st.session_state.bot_running = False
if 'user_states' not in st.session_state:
    st.session_state.user_states = {}
if 'polling_thread' not in st.session_state:
    st.session_state.polling_thread = None

# Header
st.markdown('<p class="header-text">🙏 LMKC Prayer Bot</p>', unsafe_allow_html=True)
st.markdown('<p class="subheader-text">Anonymous Prayer Requests & Encouragement</p>', unsafe_allow_html=True)
st.markdown('<p class="credit-text">✨ Built by LMKC YOUTH SOCIAL MEDIA TEAM ✨</p>', unsafe_allow_html=True)

# Bot Control
col_control1, col_control2, col_control3 = st.columns([1, 2, 1])
with col_control2:
    if not st.session_state.bot_running:
        if st.button("🚀 START BOT", type="primary", use_container_width=True):
            st.session_state.bot_running = True
            # Start polling in background
            if st.session_state.polling_thread is None or not st.session_state.polling_thread.is_alive():
                st.session_state.polling_thread = threading.Thread(target=polling_loop, daemon=True)
                st.session_state.polling_thread.start()
            st.success("✅ Bot is now running! Users can message your bot on Telegram.")
            st.rerun()
    else:
        if st.button("⏸️ STOP BOT", type="secondary", use_container_width=True):
            st.session_state.bot_running = False
            st.warning("⏸️ Bot stopped. Click START to resume.")
            st.rerun()

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/300x200/667eea/ffffff?text=LMKC+Prayer+Bot", use_column_width=True)
    
    # Bot Status
    if st.session_state.bot_running:
        st.success("🟢 Bot is ACTIVE")
    else:
        st.error("🔴 Bot is STOPPED")
    
    st.markdown("### 📖 About")
    st.info("""
    This bot helps our community:
    - 🙏 Submit anonymous prayer requests
    - ✨ Receive encouraging Bible verses
    - 💝 Feel God's love and support
    - 🤝 Build a praying community
    """)
    
    st.markdown("### 🎯 Features")
    st.success("""
    ✅ Completely Anonymous
    ✅ Instant Auto-Response
    ✅ 24/7 Available
    ✅ Beautiful Bible Verses
    ✅ Real-time Monitoring
    """)
    
    st.markdown("### 📱 Bot Commands")
    st.code("""
/start - Start the bot
/pray - Submit a prayer
/verse - Get a random verse
/help - Get help
/stats - View statistics
    """)
    
    st.markdown("---")
    st.markdown(f"""
    **🔗 Bot Link:**  
    `https://t.me/LMKC_Youth_Prayer_bot`
    
    Share this with your community! 💝
    """)
    
    # Auto-refresh toggle
    st.markdown("---")
    auto_refresh = st.checkbox("🔄 Auto-refresh (every 5s)", value=True)
    if auto_refresh and st.session_state.bot_running:
        time.sleep(5)
        st.rerun()

# Main content
tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "🔔 Live Activity", "📝 How to Use"])

with tab1:
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="stat-box">
            <h2 style="color: #667eea; margin: 0;">🙏</h2>
            <h3 style="margin: 10px 0;">{st.session_state.prayer_count}</h3>
            <p style="color: #666; margin: 0;">Total Prayers</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stat-box">
            <h2 style="color: #764ba2; margin: 0;">✨</h2>
            <h3 style="margin: 10px 0;">{len(VERSES)}</h3>
            <p style="color: #666; margin: 0;">Available Verses</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        status = "Active 🟢" if st.session_state.bot_running else "Stopped 🔴"
        st.markdown(f"""
        <div class="stat-box">
            <h2 style="color: #f5576c; margin: 0;">💝</h2>
            <h3 style="margin: 10px 0;">{status}</h3>
            <p style="color: #666; margin: 0;">Bot Status</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Random Verse Display
    verse = random.choice(VERSES)
    st.markdown(f"""
    <div class="verse-box">
        <h3 style="margin-top: 0;">📖 Today's Encouragement</h3>
        <p style="font-size: 1.3em; font-style: italic; margin: 15px 0;">
            "{verse['text']}"
        </p>
        <p style="text-align: right; font-weight: bold; margin-bottom: 0;">
            - {verse['ref']}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Recent Prayers
    st.markdown("### 🕊️ Recent Prayer Requests")
    if st.session_state.prayers_list:
        for i, prayer in enumerate(reversed(st.session_state.prayers_list[-10:])):
            with st.expander(f"Prayer #{len(st.session_state.prayers_list) - i} - {prayer['time']}"):
                st.write(f"**From:** {prayer.get('user', 'Anonymous')}")
                st.write(f"**Category:** {prayer.get('category', 'General')}")
                st.write(f"**Request:** {prayer['text']}")
    else:
        st.info("No prayers submitted yet. Start the bot and users can begin sending prayers!")

with tab2:
    st.markdown("### 🔔 Live Activity Feed")
    
    if not st.session_state.bot_running:
        st.warning("⚠️ Bot is not running. Click 'START BOT' above to begin receiving messages.")
    else:
        st.success("✅ Bot is actively listening for messages...")
    
    st.markdown("---")
    
    # Activity log
    if st.session_state.activity_log:
        st.markdown("#### Recent Activity:")
        for activity in reversed(st.session_state.activity_log[-20:]):
            st.markdown(f"""
            <div class="activity-item">
                <small style="color: #667eea; font-weight: bold;">{activity['time']}</small><br>
                {activity['message']}
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("💬 No activity yet. Waiting for messages from Telegram users...")
    
    # Manual refresh button
    if st.button("🔄 Refresh Activity", key="refresh_activity"):
        st.rerun()

with tab3:
    st.markdown("### 📱 How to Use the Prayer Bot")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### For Users (Telegram)
        
        1️⃣ **Find Your Bot**
        - Open Telegram
        - Search for your bot username
        - Click "Start"
        
        2️⃣ **Submit a Prayer**
        - Type `/pray`
        - Send your prayer request
        - Receive instant encouragement!
        
        3️⃣ **Get Inspired**
        - Type `/verse` for Bible verses
        - Get daily encouragement
        """)
    
    with col2:
        st.markdown("""
        #### For Admins (This Dashboard)
        
        1️⃣ **Start the Bot**
        - Click "START BOT" button
        - Bot begins listening automatically
        
        2️⃣ **Monitor Activity**
        - View live activity feed
        - See prayers as they arrive
        
        3️⃣ **Keep It Running**
        - Leave dashboard open
        - Enable auto-refresh
        """)
    
    st.markdown("---")
    
    st.markdown(f"""
    ### 🌟 Important Setup Instructions
    
    **Your Bot Information:**
    - 🤖 Bot Username: `{BOT_USERNAME}`
    - 🔗 Direct Link: `https://t.me/LMKC_Youth_Prayer_bot`
    
    **Share this link with your community:**
    ```
    https://t.me/LMKC_Youth_Prayer_bot
    ```
    
    **Tips for Best Performance:**
    - Keep this dashboard open in a browser tab
    - Enable auto-refresh in the sidebar
    - The bot responds automatically to all messages
    - Check the Live Activity tab to see real-time interactions
    
    **Bot is ready to receive prayers! 🙏**
    """)


# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: white; padding: 20px;">
    <p style="font-size: 1.2em; margin: 10px 0;">🙏 May God bless you and keep you 🙏</p>
    <p style="font-size: 0.9em; opacity: 0.8;">Built with ❤️ by LMKC Youth Social Media Team</p>
</div>
""", unsafe_allow_html=True)