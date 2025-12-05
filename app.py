import streamlit as st
import requests
import json
import time
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="AI Video Generator",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        font-size: 1.1rem;
        font-weight: 600;
        border-radius: 10px;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
    
    .status-box {
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
    
    .success-box {
        background-color: #d4edda;
        border-left-color: #28a745;
    }
    
    .info-box {
        background-color: #d1ecf1;
        border-left-color: #17a2b8;
    }
    
    .error-box {
        background-color: #f8d7da;
        border-left-color: #dc3545;
    }
    
    .warning-box {
        background-color: #fff3cd;
        border-left-color: #ffc107;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
        padding: 1.5rem;
        border-radius: 10px;
        text-align: center;
        margin: 0.5rem 0;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #667eea;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #6c757d;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'history' not in st.session_state:
    st.session_state.history = []
if 'webhook_url' not in st.session_state:
    st.session_state.webhook_url = "https://agentonline-u29564.vm.elestio.app/webhook-test/911d4a54-6d47-4965-b2e7-d224c044f309"
if 'last_job_id' not in st.session_state:
    st.session_state.last_job_id = None
if 'processing' not in st.session_state:
    st.session_state.processing = False

# Sidebar Configuration
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    
    # Webhook URL input
    st.markdown("### 🔗 Webhook URL")
    webhook_url = st.text_input(
        "n8n Webhook Endpoint",
        value=st.session_state.webhook_url,
        help="Enter your n8n webhook URL",
        label_visibility="collapsed"
    )
    st.session_state.webhook_url = webhook_url
    
    # Test connection button
    if st.button("🧪 Test Connection"):
        with st.spinner("Testing webhook connection..."):
            try:
                test_payload = {
                    "body": {
                        "message": {
                            "artifact": {
                                "messages": [
                                    {},
                                    {},
                                    {"message": "Test connection"}
                                ]
                            }
                        }
                    },
                    "headers": {
                        "x-request-id": f"test-{int(time.time())}"
                    }
                }
                response = requests.post(
                    webhook_url,
                    json=test_payload,
                    timeout=10
                )
                if response.status_code == 200:
                    st.success("✅ Connection successful!")
                else:
                    st.error(f"❌ Connection failed: {response.status_code}")
            except Exception as e:
                st.error(f"❌ Connection error: {str(e)}")
    
    st.divider()
    
    # Statistics
    st.markdown("### 📊 Statistics")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Videos", len(st.session_state.history))
    with col2:
        successful = sum(1 for item in st.session_state.history if item.get('status') == 'success')
        st.metric("Successful", successful)
    
    st.divider()
    
    # History
    st.markdown("### 📜 Recent History")
    if st.session_state.history:
        for idx, item in enumerate(reversed(st.session_state.history[-5:])):
            status_emoji = "✅" if item.get('status') == 'success' else "⏳" if item.get('status') == 'processing' else "❌"
            with st.expander(f"{status_emoji} {item.get('timestamp', 'N/A')[:16]}"):
                st.markdown(f"**Script Preview:** {item.get('script', 'N/A')[:100]}...")
                if item.get('job_id'):
                    st.code(f"Job ID: {item['job_id']}", language=None)
    else:
        st.info("No history yet. Generate your first video!")
    
    st.divider()
    
    # Clear history button
    if st.button("🗑️ Clear History"):
        st.session_state.history = []
        st.rerun()
    
    st.divider()
    
    # About section
    st.markdown("### ℹ️ About")
    st.markdown("""
    **AI Video Generator**
    
    Transform your text into engaging AI-powered videos with just a few clicks.
    
    Powered by:
    - Pipio AI
    - OpenAI GPT-4
    - n8n Automation
    """)

# Main content
st.markdown('<h1 class="main-header">🎬 AI Video Generator</h1>', unsafe_allow_html=True)

st.markdown("""
<div style="text-align: center; margin-bottom: 2rem; color: #6c757d; font-size: 1.1rem;">
    Transform your ideas into professional AI-generated videos instantly
</div>
""", unsafe_allow_html=True)

# Create tabs for different input methods
tab1, tab2, tab3 = st.tabs(["📝 Simple Text", "✨ Advanced Editor", "🎯 Templates"])

with tab1:
    st.markdown("### Write Your Script")
    st.markdown("Enter the text you want to convert into a video. Our AI will automatically optimize it for video narration.")
    
    user_script = st.text_area(
        "Your Message",
        height=200,
        placeholder="Enter your message here. For example:\n\nHello! Welcome to our revolutionary product. Today, I'm excited to show you how our AI-powered solution can transform your business...",
        help="Write naturally - our AI will format it for video",
        label_visibility="collapsed"
    )
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_btn = st.button("🚀 Generate Video", key="generate1")

with tab2:
    st.markdown("### Advanced Script Editor")
    st.markdown("Fine-tune your script with additional parameters")
    
    col1, col2 = st.columns(2)
    
    with col1:
        tone = st.selectbox(
            "Tone",
            ["Professional", "Casual", "Enthusiastic", "Educational", "Inspirational"],
            help="Choose the tone for your video"
        )
        
        duration_target = st.slider(
            "Target Duration (seconds)",
            min_value=30,
            max_value=180,
            value=60,
            step=15,
            help="Approximate video duration"
        )
    
    with col2:
        pacing = st.selectbox(
            "Speaking Pace",
            ["Slow", "Normal", "Fast"],
            index=1,
            help="How fast the narration should be"
        )
        
        add_examples = st.checkbox(
            "Add Examples",
            value=False,
            help="AI will add relevant examples to your script"
        )
    
    advanced_script = st.text_area(
        "Your Message",
        height=200,
        placeholder="Enter your core message here...",
        key="advanced_script",
        label_visibility="collapsed"
    )
    
    # Build context for AI
    context_parts = []
    if tone != "Professional":
        context_parts.append(f"Use a {tone.lower()} tone.")
    if pacing != "Normal":
        context_parts.append(f"Speak at a {pacing.lower()} pace.")
    if add_examples:
        context_parts.append("Include relevant examples.")
    
    if context_parts:
        st.info(f"AI Instructions: {' '.join(context_parts)}")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_btn_advanced = st.button("🚀 Generate Video", key="generate2")

with tab3:
    st.markdown("### Quick Templates")
    st.markdown("Start with a pre-built template")
    
    templates = {
        "Product Launch": "Introducing our groundbreaking new product that will revolutionize the way you work. With cutting-edge technology and intuitive design, we're bringing the future to your fingertips today.",
        "Company Introduction": "Welcome to our company. We're a team of passionate innovators dedicated to solving real-world problems. With over a decade of experience, we've helped thousands of clients achieve their goals.",
        "Educational Content": "Today, we're going to learn about an important concept that will help you understand this topic better. Let's break it down step by step, starting with the fundamentals.",
        "Marketing Promo": "Don't miss out on this incredible opportunity! For a limited time only, we're offering an exclusive deal that you won't find anywhere else. Join thousands of satisfied customers today.",
        "Testimonial": "I've been using this service for six months now, and it has completely transformed my business. The results speak for themselves - increased productivity, better outcomes, and amazing support."
    }
    
    selected_template = st.selectbox(
        "Choose a Template",
        list(templates.keys()),
        help="Select a template to customize"
    )
    
    template_script = st.text_area(
        "Edit Template",
        value=templates[selected_template],
        height=150,
        key="template_script"
    )
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_btn_template = st.button("🚀 Generate Video", key="generate3")

# Processing logic
def send_to_webhook(script_content):
    """Send script to n8n webhook"""
    try:
        payload = {
            "body": {
                "message": {
                    "artifact": {
                        "messages": [
                            {},
                            {},
                            {"message": script_content}
                        ]
                    }
                }
            },
            "headers": {
                "x-request-id": f"streamlit-{int(time.time())}"
            }
        }
        
        response = requests.post(
            st.session_state.webhook_url,
            json=payload,
            timeout=30
        )
        
        return response
    except Exception as e:
        raise Exception(f"Webhook request failed: {str(e)}")

# Handle button clicks
script_to_process = None
if generate_btn and user_script:
    script_to_process = user_script
elif generate_btn_advanced and advanced_script:
    # Add context to script
    context = " ".join(context_parts) if context_parts else ""
    script_to_process = f"{context}\n\n{advanced_script}" if context else advanced_script
elif generate_btn_template and template_script:
    script_to_process = template_script

# Process the script
if script_to_process:
    if len(script_to_process.strip()) < 20:
        st.error("❌ Please enter at least 20 characters for your script.")
    else:
        with st.spinner("🎬 Sending your script to AI video generator..."):
            try:
                response = send_to_webhook(script_to_process)
                
                if response.status_code == 200:
                    response_data = response.json()
                    job_id = response_data.get('jobId', 'N/A')
                    st.session_state.last_job_id = job_id
                    
                    # Add to history
                    history_item = {
                        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'script': script_to_process[:200],
                        'job_id': job_id,
                        'status': 'processing'
                    }
                    st.session_state.history.append(history_item)
                    
                    st.markdown(f"""
                    <div class="status-box success-box">
                        <h3>✅ Video Generation Started!</h3>
                        <p><strong>Job ID:</strong> <code>{job_id}</code></p>
                        <p>Your video is being generated. This typically takes 3-5 minutes.</p>
                        <p>You'll receive an email notification when it's ready!</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Show processing info
                    st.info("💡 **What happens next:**\n\n1. ✍️ AI optimizes your script for video narration\n2. 🎭 Avatar is generated with your script\n3. 🎙️ Voice synthesis is applied\n4. 🎬 Video is rendered\n5. 📧 Email is sent with your video link")
                    
                    # Show metrics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-value">{len(script_to_process.split())}</div>
                            <div class="metric-label">Words</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col2:
                        est_duration = len(script_to_process.split()) / 2.5
                        st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-value">{int(est_duration)}s</div>
                            <div class="metric-label">Est. Duration</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col3:
                        st.markdown(f"""
                        <div class="metric-card">
                            <div class="metric-value">3-5</div>
                            <div class="metric-label">Minutes Wait</div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                else:
                    st.markdown(f"""
                    <div class="status-box error-box">
                        <h3>❌ Error</h3>
                        <p>Failed to generate video. Status code: {response.status_code}</p>
                        <p>{response.text}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
            except Exception as e:
                st.markdown(f"""
                <div class="status-box error-box">
                    <h3>❌ Connection Error</h3>
                    <p>{str(e)}</p>
                    <p>Please check your webhook URL in the sidebar.</p>
                </div>
                """, unsafe_allow_html=True)

# Additional information section
st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    ### 🎯 Features
    - AI-optimized scripts
    - Professional avatars
    - Natural voice synthesis
    - Fast processing
    - Email delivery
    """)

with col2:
    st.markdown("""
    ### ⚡ Quick Tips
    - Write naturally
    - Keep it concise
    - Use clear language
    - Check your email
    - Save the video link
    """)

with col3:
    st.markdown("""
    ### 📧 Delivery
    - Email notification
    - Direct video link
    - Download ready
    - HD quality
    - Instant access
    """)

st.divider()

# Footer
st.markdown("""
<div style="text-align: center; color: #6c757d; padding: 2rem 0;">
    <p>Made with ❤️ using Streamlit, n8n, and Pipio AI</p>
    <p style="font-size: 0.8rem;">© 2024 AI Video Generator. All rights reserved.</p>
</div>
""", unsafe_allow_html=True)
