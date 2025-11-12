import streamlit as st
import requests
import json
import time
from datetime import datetime

# Bot Configuration
BOT_TOKEN = "8404651703:AAGwEo70d9A-ZEcpstn3vPVAJGSQQSN9hHw"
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
        response = requests.post(url, json=payload)
        return response.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}

def get_updates(offset=None):
    """Get updates from Telegram"""
    url = f"{BASE_URL}/getUpdates"
    params = {"timeout": 30, "offset": offset}
    try:
        response = requests.get(url, params=params)
        return response.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}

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
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="header-text">🙏 LMKC Prayer Bot</p>', unsafe_allow_html=True)
st.markdown('<p class="subheader-text">Anonymous Prayer Requests & Encouragement</p>', unsafe_allow_html=True)
st.markdown('<p class="credit-text">✨ Built by LMKC YOUTH SOCIAL MEDIA TEAM ✨</p>', unsafe_allow_html=True)

# Initialize session state
if 'prayer_count' not in st.session_state:
    st.session_state.prayer_count = 0
if 'last_offset' not in st.session_state:
    st.session_state.last_offset = None
if 'prayers_list' not in st.session_state:
    st.session_state.prayers_list = []

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/300x200/667eea/ffffff?text=LMKC+Prayer+Bot", use_container_width=True)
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
    ✅ Instant Encouragement
    ✅ 24/7 Available
    ✅ Beautiful Bible Verses
    ✅ Prayer Categories
    """)
    
    st.markdown("### 📱 Bot Commands")
    st.code("""
/start - Start the bot
/pray - Submit a prayer
/verse - Get a random verse
/help - Get help
/stats - View statistics
    """)

# Main content
tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "🔄 Live Monitor", "📝 How to Use"])

with tab1:
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="stat-box">
            <h2 style="color: #667eea; margin: 0;">🙏</h2>
            <h3 style="margin: 10px 0;">{}</h3>
            <p style="color: #666; margin: 0;">Total Prayers</p>
        </div>
        """.format(st.session_state.prayer_count), unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="stat-box">
            <h2 style="color: #764ba2; margin: 0;">✨</h2>
            <h3 style="margin: 10px 0;">{}</h3>
            <p style="color: #666; margin: 0;">Available Verses</p>
        </div>
        """.format(len(VERSES)), unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="stat-box">
            <h2 style="color: #f5576c; margin: 0;">💝</h2>
            <h3 style="margin: 10px 0;">Active</h3>
            <p style="color: #666; margin: 0;">Bot Status</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Random Verse Display
    import random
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
        for i, prayer in enumerate(reversed(st.session_state.prayers_list[-5:])):
            with st.expander(f"Prayer #{len(st.session_state.prayers_list) - i} - {prayer['time']}"):
                st.write(f"**Category:** {prayer.get('category', 'General')}")
                st.write(f"**Request:** {prayer['text']}")
    else:
        st.info("No prayers submitted yet. Waiting for prayer requests...")

with tab2:
    st.markdown("### 🔄 Live Bot Monitor")
    st.info("Monitoring incoming messages from Telegram...")
    
    if st.button("🔄 Refresh Messages", type="primary"):
        with st.spinner("Checking for new messages..."):
            updates = get_updates(st.session_state.last_offset)
            
            if updates.get("ok"):
                results = updates.get("result", [])
                
                if results:
                    for update in results:
                        st.session_state.last_offset = update["update_id"] + 1
                        
                        if "message" in update:
                            msg = update["message"]
                            chat_id = msg["chat"]["id"]
                            text = msg.get("text", "")
                            user = msg["from"].get("first_name", "User")
                            
                            if text.startswith("/start"):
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
                                st.success(f"✅ Welcomed new user: {user}")
                            
                            elif text.startswith("/pray"):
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
                                st.info(f"📝 {user} is submitting a prayer...")
                            
                            elif text.startswith("/verse"):
                                verse = random.choice(VERSES)
                                verse_msg = f"""
✨ <b>Encouraging Word for You</b> ✨

<i>"{verse['text']}"</i>

<b>- {verse['ref']}</b>

May this verse bring you peace and strength today! 🙏💝
"""
                                send_telegram_message(chat_id, verse_msg)
                                st.success(f"📖 Sent verse to {user}")
                            
                            elif text.startswith("/help"):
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
                                st.info(f"❓ Sent help to {user}")
                            
                            elif text.startswith("/stats"):
                                stats_msg = f"""
📊 <b>LMKC Prayer Bot Statistics</b>

🙏 Total Prayers: {st.session_state.prayer_count}
📖 Available Verses: {len(VERSES)}
💝 Bot Status: Active
✨ Built by: LMKC Youth Social Media Team

Thank you for being part of our praying community! 🙏
"""
                                send_telegram_message(chat_id, stats_msg)
                                st.success(f"📊 Sent stats to {user}")
                            
                            elif not text.startswith("/"):
                                # This is a prayer request
                                st.session_state.prayer_count += 1
                                st.session_state.prayers_list.append({
                                    "text": text,
                                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                    "category": "General"
                                })
                                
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
                                st.success(f"✅ Prayer received from {user}")
                                st.balloons()
                    
                    st.rerun()
                else:
                    st.info("No new messages at this time.")
            else:
                st.error(f"Error: {updates.get('error', 'Unknown error')}")

with tab3:
    st.markdown("### 📱 How to Use the Prayer Bot")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### For Users (Telegram)
        
        1️⃣ **Start the Bot**
        - Search for your bot on Telegram
        - Click "Start" or type `/start`
        
        2️⃣ **Submit a Prayer**
        - Type `/pray`
        - Send your prayer request
        - Receive encouragement!
        
        3️⃣ **Get Inspired**
        - Type `/verse` for Bible verses
        - Get daily encouragement
        """)
    
    with col2:
        st.markdown("""
        #### For Admins (This Dashboard)
        
        1️⃣ **Monitor Activity**
        - View total prayers received
        - See recent prayer requests
        
        2️⃣ **Live Updates**
        - Click "Refresh Messages"
        - Bot auto-responds to users
        
        3️⃣ **Stay Connected**
        - Keep dashboard open
        - Bot runs 24/7
        """)
    
    st.markdown("---")
    st.markdown("""
    ### 🌟 Bot Link
    To find your bot on Telegram, search for the bot username provided by @BotFather
    or share the link: `t.me/YOUR_BOT_USERNAME`
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: white; padding: 20px;">
    <p style="font-size: 1.2em; margin: 10px 0;">🙏 May God bless you and keep you 🙏</p>
    <p style="font-size: 0.9em; opacity: 0.8;">Built with ❤️ by LMKC Youth Social Media Team</p>
</div>
""", unsafe_allow_html=True)