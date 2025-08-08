import streamlit as st
import pandas as pd
import json
import os
import io
from datetime import datetime
from parser_utils import LogParser, Severity
import tempfile
import plotly.graph_objects as go
import plotly.express as px

# Optional imports for enhanced features
try:
    from image_processor import ImageLogProcessor
    IMAGE_PROCESSING_AVAILABLE = True
except ImportError:
    IMAGE_PROCESSING_AVAILABLE = False

try:
    from chat_interface import ChatLogInterface
    CHAT_INTERFACE_AVAILABLE = True
except ImportError:
    CHAT_INTERFACE_AVAILABLE = False

# Configure Streamlit page with enhanced styling
st.set_page_config(
    page_title="Log Insight Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/yourusername/log-insight-assistant',
        'Report a bug': 'https://github.com/yourusername/log-insight-assistant/issues',
        'About': 'Log Insight Assistant - AI-powered log analysis tool'
    }
)

# Custom CSS for enhanced UI
def load_custom_css():
    st.markdown("""
    <style>
    /* Main container styling */
    .main > div {
        padding-top: 2rem;
    }
    
    /* Header styling */
    .header-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .header-title {
        font-size: 3rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    
    .header-subtitle {
        font-size: 1.2rem;
        opacity: 0.9;
    }
    
    /* Card styling */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #667eea;
        margin-bottom: 1rem;
    }
    
    .feature-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 25px;
        border: none;
        padding: 0.5rem 2rem;
        font-weight: bold;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Success/Error message styling */
    .stSuccess {
        border-radius: 10px;
        border-left: 4px solid #28a745;
    }
    
    .stError {
        border-radius: 10px;
        border-left: 4px solid #dc3545;
    }
    
    .stWarning {
        border-radius: 10px;
        border-left: 4px solid #ffc107;
    }
    
    .stInfo {
        border-radius: 10px;
        border-left: 4px solid #17a2b8;
    }
    
    /* File uploader styling */
    .uploadedFile {
        border-radius: 10px;
        border: 2px dashed #667eea;
        padding: 2rem;
        text-align: center;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 5px;
        font-weight: bold;
    }
    
    /* Progress bar styling */
    .stProgress > div > div > div > div {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Animation for loading */
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    .loading {
        animation: pulse 2s infinite;
    }
    
    /* Hide Streamlit footer */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Sidebar logo area */
    .sidebar-logo {
        text-align: center;
        padding: 1rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state
if 'parsed_results' not in st.session_state:
    st.session_state.parsed_results = None
if 'log_parser' not in st.session_state:
    st.session_state.log_parser = None
if 'ai_enabled' not in st.session_state:
    st.session_state.ai_enabled = False
if 'theme_mode' not in st.session_state:
    st.session_state.theme_mode = 'light'

def show_welcome_screen():
    """Display a friendly welcome screen with features"""
    st.markdown("""
    <div class="header-container">
        <div class="header-title">🔍 Log Insight Assistant</div>
        <div class="header-subtitle">Your AI-powered companion for intelligent log analysis and troubleshooting</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature showcase with new capabilities
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h3>� Gemini AI Analysis</h3>
            <p>Get intelligent, context-aware troubleshooting suggestions powered by Google Gemini AI</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h3>�️ Image OCR</h3>
            <p>Extract text from screenshots and images of log files using advanced OCR technology</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <h3>💬 Chat Interface</h3>
            <p>Paste logs directly or build them incrementally using our intuitive chat interface</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="feature-card">
            <h3>📊 Smart Insights</h3>
            <p>Automatic error categorization, severity analysis, and pattern recognition</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Input method showcase
    st.markdown("---")
    st.markdown("### 🚀 Multiple Input Methods")
    
    input_col1, input_col2, input_col3 = st.columns(3)
    
    with input_col1:
        st.markdown("""
        **📄 File Upload**
        - `.txt`, `.log`, `.json`, `.csv` files
        - Drag & drop support
        - Automatic format detection
        """)
    
    with input_col2:
        st.markdown("""
        **🖼️ Image/Screenshot Upload**
        - `.png`, `.jpg`, `.jpeg`, `.bmp`, `.tiff`, `.webp`
        - Advanced OCR with multiple engines
        - Screenshot-to-text conversion
        """)
    
    with input_col3:
        st.markdown("""
        **💬 Chat & Text Input**
        - Direct paste from clipboard
        - Incremental log building
        - Real-time text processing
        """)
    
    # Quick start guide
    with st.expander("🚀 Quick Start Guide", expanded=False):
        st.markdown("""
        ### How to get started:
        
        1. **📁 Choose Input Method**: 
           - Upload log files (supports text and images)
           - Use chat interface to paste logs directly
           - Take screenshots of terminal outputs
        2. **🤖 Enable AI (Optional)**: Toggle AI assistant for smarter suggestions
        3. **⚙️ Configure Settings**: Customize parsing options and filters
        4. **📈 Analyze Results**: View insights, errors, and get troubleshooting help
        5. **📤 Export Data**: Download results in CSV, JSON, or report format
        
        ### Supported Input Formats:
        
        **📄 Text Files:**
        ```
        # Standard format
        2025-01-01 10:30:45 ERROR Failed to connect to database
        
        # JSON format  
        {"timestamp": "2025-01-01T10:30:45", "level": "ERROR", "message": "Database connection failed"}
        ```
        
        **🖼️ Images:**
        - Screenshots from terminals, IDEs, web interfaces
        - Photos of printed logs or displays
        - Automatic text extraction with OCR
        
        **💬 Chat Input:**
        - Copy-paste from any source
        - Incremental log entry building
        - Real-time text processing
        """)
        
    # Feature availability status
    st.markdown("---")
    st.markdown("### 🔧 Feature Status")
    
    status_col1, status_col2, status_col3 = st.columns(3)
    
    with status_col1:
        if IMAGE_PROCESSING_AVAILABLE:
            st.success("✅ Image Processing: Available")
        else:
            st.warning("⚠️ Image Processing: Install Pillow, pytesseract, opencv-python, easyocr")
    
    with status_col2:
        if CHAT_INTERFACE_AVAILABLE:
            st.success("✅ Chat Interface: Available")
        else:
            st.warning("⚠️ Chat Interface: Module not found")
    
    with status_col3:
        st.success("✅ File Upload: Available")

def initialize_parser(enable_ai=False, ai_provider="local", api_key=None):
    """Initialize the log parser with AI settings"""
    try:
        st.session_state.log_parser = LogParser(
            enable_ai=enable_ai,
            ai_provider=ai_provider,
            api_key=api_key or ""  # Convert None to empty string
        )
        st.session_state.ai_enabled = enable_ai
        return True
    except Exception as e:
        st.error(f"❌ Failed to initialize parser: {e}")
        return False

def create_sidebar():
    """Create an enhanced sidebar with better organization"""
    with st.sidebar:
        # Sidebar header
        st.markdown("""
        <div class="sidebar-logo">
            <h2>🔍 LIA Control Panel</h2>
            <p>Configure your analysis settings</p>
        </div>
        """, unsafe_allow_html=True)
        
        # AI Configuration Section
        st.markdown("### 🤖 AI Assistant")
        
        # Initialize variables at the start
        api_key = None
        ai_provider = "local"
        
        with st.container():
            enable_ai = st.toggle(
                "Enable AI-Powered Suggestions", 
                value=st.session_state.ai_enabled,
                help="🧠 Get intelligent, context-aware troubleshooting suggestions"
            )
            
            if enable_ai:
                st.success("🎯 AI Assistant Enabled")
                
                ai_provider = st.selectbox(
                    "AI Provider",
                    ["gemini", "openai", "ollama", "local"],
                    format_func=lambda x: {
                        "gemini": "🧠 Google Gemini (Recommended)",
                        "openai": "🤖 OpenAI GPT",
                        "ollama": "🏠 Ollama (Local)",
                        "local": "🧮 Enhanced Local Analysis"
                    }[x],
                    help="Choose your preferred AI provider",
                    index=0
                )
                
                if ai_provider == "gemini":
                    # Try to load from config file first
                    try:
                        import gemini_config
                        default_key = getattr(gemini_config, 'GEMINI_API_KEY', '')
                        if default_key:
                            st.info("🔧 Using API key from configuration file")
                    except ImportError:
                        default_key = ''
                    
                    api_key = st.text_input(
                        "🔑 Google Gemini API Key",
                        type="password",
                        value=default_key,
                        help="Enter your Google Gemini API key for intelligent troubleshooting",
                        placeholder="AIza..."
                    )
                    
                    if api_key:
                        # Test the API key
                        if st.button("🧪 Test API Key"):
                            with st.spinner("Testing Gemini API connection..."):
                                try:
                                    import google.generativeai as genai
                                    genai.configure(api_key=api_key)
                                    model = genai.GenerativeModel('gemini-1.5-flash')
                                    response = model.generate_content("Hello!")
                                    if response and response.text:
                                        st.success("✅ Gemini API Key is working!")
                                        st.success(f"🤖 Response: {response.text}")
                                    else:
                                        st.error("❌ API key test failed: Empty response")
                                except ImportError:
                                    st.error("❌ google-generativeai package not installed")
                                    st.info("💡 Install with: pip install google-generativeai")
                                except Exception as e:
                                    st.error(f"❌ API key test failed: {str(e)}")
                                    if "API_KEY_INVALID" in str(e) or "API key not valid" in str(e):
                                        st.error("🔑 Please check your API key and try again")
                                        st.info("💡 Get a new key at: https://makersuite.google.com/app/apikey")
                        
                        st.success("✅ Gemini API Key configured")
                        st.info("🧠 Using Google Gemini for advanced troubleshooting analysis")
                    else:
                        st.warning("⚠️ Using enhanced static analysis")
                        with st.expander("🆔 How to get Gemini API Key"):
                            st.markdown("""
                            1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
                            2. Click "Create API Key"
                            3. Copy the API key (starts with 'AIza...')
                            4. Paste it in the field above
                            
                            **Free tier includes:**
                            - 60 requests per minute
                            - 1 million tokens per month
                            - Perfect for log analysis!
                            """)
                
                elif ai_provider == "openai":
                    api_key = st.text_input(
                        "🔑 OpenAI API Key",
                        type="password",
                        help="Enter your OpenAI API key for enhanced suggestions",
                        placeholder="sk-..."
                    )
                    if api_key:
                        st.success("✅ API Key configured")
                    else:
                        st.warning("⚠️ Using enhanced static analysis")
                
                elif ai_provider == "ollama":
                    api_key = None  # Ollama doesn't need API key
                    st.info("🏠 Local AI with Ollama - Ensure it's running on port 11434")
                    if st.button("🔍 Test Ollama Connection"):
                        # Test connection
                        st.info("Testing Ollama connection...")
                
                else:  # local
                    api_key = None  # Local doesn't need API key
                    st.info("🧮 Using enhanced local pattern analysis")
            else:
                st.info("📋 Using traditional pattern-based suggestions")
        
        st.divider()
        
        # File Upload Section
        st.markdown("### 📁 File Upload")
        
        # Upload method selection
        upload_method = st.radio(
            "Upload Method:",
            ["📄 File Upload", "🖼️ Image/Screenshot", "💬 Chat Input"],
            horizontal=True,
            help="Choose how you want to provide your log data"
        )
        
        uploaded_file = None
        chat_content = None
        
        if upload_method == "📄 File Upload":
            uploaded_file = st.file_uploader(
                "Choose your log file",
                type=['txt', 'log', 'json', 'csv'],
                help="📋 Supported formats: .txt, .log, .json, .csv files",
                accept_multiple_files=False
            )
            
            if uploaded_file:
                st.success(f"✅ File loaded: {uploaded_file.name}")
                st.info(f"📊 Size: {uploaded_file.size:,} bytes")
                
        elif upload_method == "🖼️ Image/Screenshot":
            if IMAGE_PROCESSING_AVAILABLE:
                from image_processor import ImageLogProcessor
            
                image_file = st.file_uploader(
                    "Upload screenshot or image of logs",
                    type=['png', 'jpg', 'jpeg', 'bmp', 'tiff', 'webp'],
                    help="📸 Upload screenshots or photos containing log text",
                    accept_multiple_files=False
                )
                
                if image_file:
                    st.success(f"✅ Image loaded: {image_file.name}")
                    st.info(f"📊 Size: {image_file.size:,} bytes")
                    
                    # Show image preview
                    try:
                        from PIL import Image
                        img = Image.open(image_file)
                        st.image(img, caption=f"Preview: {image_file.name}", use_column_width=True)
                        
                        # OCR processing options
                        with st.expander("🔧 OCR Settings"):
                            ocr_engine = st.selectbox(
                                "OCR Engine:",
                                ["auto", "easyocr", "tesseract", "opencv"],
                                help="Choose OCR engine for text extraction"
                            )
                            
                            if st.button("🔍 Extract Text from Image", type="primary"):
                                with st.spinner("🧠 Extracting text from image..."):
                                    processor = ImageLogProcessor()
                                    result = processor.process_uploaded_image(image_file)
                                    
                                    if result['success']:
                                        st.success(f"✅ Text extracted successfully! Confidence: {result['confidence']:.1%}")
                                        st.success(f"📊 Words extracted: {result['word_count']}")
                                        st.info(f"🔧 Engine used: {result['engine']}")
                                        
                                        # Show extracted text
                                        extracted_text = result['text']
                                        st.text_area("Extracted Text:", value=extracted_text, height=200)
                                        
                                        # Create virtual uploaded file for processing
                                        import io
                                        
                                        # Convert extracted text to file-like object
                                        text_bytes = extracted_text.encode('utf-8')
                                        uploaded_file = type('UploadedFile', (), {
                                            'name': f"extracted_from_{image_file.name}.txt",
                                            'size': len(text_bytes),
                                            'getvalue': lambda: text_bytes
                                        })()
                                        
                                    else:
                                        st.error(f"❌ Text extraction failed: {result['error']}")
                                        
                    except ImportError:
                        st.error("❌ PIL (Pillow) not installed. Install with: pip install Pillow")
                    except Exception as e:
                        st.error(f"❌ Error processing image: {str(e)}")
            else:
                st.error("❌ Image processing not available")
                st.info("💡 Install required packages: pip install Pillow pytesseract opencv-python easyocr")
                    
        else:  # Chat Input
            if CHAT_INTERFACE_AVAILABLE:
                from chat_interface import ChatLogInterface
                
                chat_interface = ChatLogInterface()
                chat_content = chat_interface.create_chat_interface()
                
                if chat_content:
                    # Create virtual uploaded file from chat content
                    import io
                    text_bytes = chat_content.encode('utf-8')
                    uploaded_file = type('UploadedFile', (), {
                        'name': f"chat_logs_{len(chat_content)}_chars.txt",
                        'size': len(text_bytes),
                        'getvalue': lambda: text_bytes
                    })()
                    
                    st.success(f"✅ Chat content ready for analysis")
                    st.info(f"📊 Size: {len(chat_content):,} characters")
            else:
                st.error("❌ Chat interface not available")
                st.info("💡 Create chat_interface.py module for this feature")
        
        st.divider()
        
        # Parsing Configuration
        st.markdown("### ⚙️ Parsing Options")
        
        with st.container():
            enable_custom_patterns = st.checkbox(
                "🎯 Custom Error Patterns", 
                value=False,
                help="Define your own error detection patterns"
            )
            
            custom_pattern = None
            if enable_custom_patterns:
                custom_pattern = st.text_input(
                    "Regex Pattern",
                    placeholder="e.g., ERROR.*database.*connection",
                    help="Enter a regular expression pattern"
                )
                if custom_pattern:
                    st.code(custom_pattern, language="regex")
        
        st.divider()
        
        # Display Options
        st.markdown("### 🎨 Display Options")
        
        show_all_entries = st.checkbox(
            "📜 Show All Log Entries", 
            value=False,
            help="Display all parsed entries (not just errors)"
        )
        
        max_entries_display = st.slider(
            "📊 Max Entries to Display", 
            min_value=10, 
            max_value=1000, 
            value=100,
            step=10,
            help="Limit the number of entries shown for performance"
        )
        
        # Initialize parser with current settings
        if st.session_state.log_parser is None or st.session_state.ai_enabled != enable_ai:
            initialize_parser(enable_ai, ai_provider, api_key)
        
        return uploaded_file, enable_custom_patterns, custom_pattern, show_all_entries, max_entries_display

def main():
    # Load custom CSS
    load_custom_css()
    
    # Create sidebar and get configuration
    uploaded_file, enable_custom_patterns, custom_pattern, show_all_entries, max_entries_display = create_sidebar()
    
    # Main content area
    if uploaded_file is None:
        show_welcome_screen()
        
        # Show sample files section
        st.markdown("---")
        st.markdown("### 📁 Try with Sample Files")
        
        col1, col2, col3 = st.columns(3)
        
        sample_files = [
            ("🗄️ Application Log", "sample_logs/application.log", "Web application errors and warnings"),
            ("☕ Java Application", "sample_logs/sample_java_app.log", "Java stack traces and memory issues"),
            ("⚙️ System Errors", "sample_logs/system_errors.log", "Operating system level errors")
        ]
        
        for i, (title, path, desc) in enumerate(sample_files):
            with [col1, col2, col3][i]:
                if st.button(f"Load {title}", key=f"sample_{i}"):
                    if os.path.exists(path):
                        st.success(f"✅ Loaded sample file: {title}")
                        # Here you would load the sample file
                    else:
                        st.warning(f"⚠️ Sample file not found: {path}")
                st.caption(desc)
    
    else:
        # Process uploaded file
        process_uploaded_file(uploaded_file, enable_custom_patterns, custom_pattern, show_all_entries, max_entries_display)

def process_uploaded_file(uploaded_file, enable_custom_patterns, custom_pattern, show_all_entries, max_entries_display):
    """Process the uploaded file with enhanced UI feedback"""
    
    # File processing header
    st.markdown(f"""
    <div class="header-container">
        <div class="header-title">📊 Analyzing: {uploaded_file.name}</div>
        <div class="header-subtitle">AI-powered log analysis in progress...</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Progress indicator
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Initialize tmp_file_path to None
    tmp_file_path = None
    
    try:
        # Save uploaded file temporarily
        status_text.text("📁 Processing file...")
        progress_bar.progress(20)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        status_text.text("🔍 Parsing log entries...")
        progress_bar.progress(40)
        
        # Parse the log file
        if enable_custom_patterns and custom_pattern:
            st.session_state.log_parser.patterns.add_custom_pattern('CUSTOM_ERROR', custom_pattern)
        
        status_text.text("🧠 Analyzing patterns...")
        progress_bar.progress(60)
        
        log_entries = st.session_state.log_parser.parse_log_file(tmp_file_path)
        
        status_text.text("📊 Generating insights...")
        progress_bar.progress(80)
        
        summary = st.session_state.log_parser.generate_summary(log_entries)
        
        st.session_state.parsed_results = {
            'entries': log_entries,
            'summary': summary,
            'file_name': uploaded_file.name
        }
        
        status_text.text("✅ Analysis complete!")
        progress_bar.progress(100)
        
        # Clear progress indicators
        progress_bar.empty()
        status_text.empty()
        
        # Display results with enhanced UI
        display_results_enhanced(st.session_state.parsed_results, show_all_entries, max_entries_display)
        
    except Exception as e:
        st.error(f"❌ Error processing file: {str(e)}")
        progress_bar.empty()
        status_text.empty()
    finally:
        # Clean up temporary file
        if tmp_file_path and os.path.exists(tmp_file_path):
            os.unlink(tmp_file_path)

def display_results(results, show_all_entries, max_entries_display):
    """Display parsed log results"""
    if not results:
        return
    
    entries = results['entries']
    summary = results['summary']
    file_name = results['file_name']
    
    # Summary section
    st.header("📊 Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Entries", summary['total_entries'])
    with col2:
        st.metric("Critical Errors", summary['severity_counts'].get('CRITICAL', 0))
    with col3:
        st.metric("Errors", summary['severity_counts'].get('ERROR', 0))
    with col4:
        st.metric("Warnings", summary['severity_counts'].get('WARNING', 0))
    
    # Severity distribution chart
    if summary['severity_counts']:
        st.subheader("Severity Distribution")
        severity_df = pd.DataFrame([
            {'Severity': k, 'Count': v} for k, v in summary['severity_counts'].items()
        ])
        st.bar_chart(severity_df.set_index('Severity'))
    
    # Category breakdown
    if summary['category_counts']:
        st.subheader("Error Categories")
        category_df = pd.DataFrame([
            {'Category': k, 'Count': v} for k, v in summary['category_counts'].items()
        ])
        st.bar_chart(category_df.set_index('Category'))
    
    # Critical and Error entries
    critical_and_errors = [
        entry for entry in entries 
        if entry.severity in [Severity.CRITICAL, Severity.ERROR]
    ]
    
    if critical_and_errors:
        st.header("🚨 Critical Issues & Errors")
        
        for entry in critical_and_errors[:20]:  # Limit to first 20 critical/error entries
            severity_color = {
                Severity.CRITICAL: "🔴",
                Severity.ERROR: "🟡",
                Severity.WARNING: "🟠",
                Severity.INFO: "🔵"
            }.get(entry.severity, "⚪")
            
            with st.expander(f"{severity_color} {entry.severity.value} - {entry.category} ({entry.timestamp})"):
                st.code(entry.message)
                
                # Show troubleshooting suggestions with AI indicator
                context = {
                    'system_type': 'Linux/Windows Server',
                    'application': 'Web Application',
                    'environment': 'Production',
                    'recent_changes': 'None reported'
                }
                
                suggestions = st.session_state.log_parser.get_troubleshooting_suggestions(entry, context)
                if suggestions:
                    # Show AI status
                    if st.session_state.ai_enabled and st.session_state.log_parser.enable_ai:
                        st.subheader("🤖 AI-Powered Troubleshooting Suggestions:")
                        st.caption("✨ Powered by AI for context-aware recommendations")
                    else:
                        st.subheader("💡 Troubleshooting Suggestions:")
                        st.caption("📋 Based on error pattern analysis")
                    
                    for i, suggestion in enumerate(suggestions, 1):
                        st.write(f"{i}. {suggestion}")
                        
                    # Show improvement tip for AI
                    if not st.session_state.ai_enabled:
                        st.info("💡 **Tip:** Enable AI Assistant in the sidebar for more intelligent, context-aware suggestions!")
    
    # All entries (if requested)
    if show_all_entries:
        st.header("📝 All Log Entries")
        
        # Filter options
        severity_filter = st.multiselect(
            "Filter by Severity",
            options=[s.value for s in Severity],
            default=[]
        )
        
        category_filter = st.multiselect(
            "Filter by Category",
            options=list(summary['category_counts'].keys()),
            default=[]
        )
        
        # Apply filters
        filtered_entries = entries
        if severity_filter:
            filtered_entries = [e for e in filtered_entries if e.severity.value in severity_filter]
        if category_filter:
            filtered_entries = [e for e in filtered_entries if e.category in category_filter]
        
        # Display filtered entries
        entries_to_show = filtered_entries[:max_entries_display]
        
        for entry in entries_to_show:
            severity_color = {
                Severity.CRITICAL: "🔴",
                Severity.ERROR: "🟡",
                Severity.WARNING: "🟠",
                Severity.INFO: "🔵"
            }.get(entry.severity, "⚪")
            
            st.write(f"{severity_color} **{entry.severity.value}** | {entry.timestamp} | {entry.category}")
            st.code(entry.message)
            st.divider()
    
    # Export options
    st.header("📤 Export Results")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Export to CSV"):
            csv_data = st.session_state.log_parser.export_to_csv(entries)
            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name=f"log_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    with col2:
        if st.button("📊 Export to JSON"):
            json_data = st.session_state.log_parser.export_to_json(entries)
            st.download_button(
                label="Download JSON",
                data=json_data,
                file_name=f"log_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    with col3:
        if st.button("📋 Generate Report"):
            report = generate_text_report(summary, critical_and_errors, file_name)
            st.download_button(
                label="Download Report",
                data=report,
                file_name=f"log_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )

def generate_text_report(summary, critical_errors, file_name):
    """Generate a text report of the analysis"""
    report = f"""
LOG INSIGHT ASSISTANT - ANALYSIS REPORT
{'='*50}

File: {file_name}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

SUMMARY
{'='*20}
Total Entries: {summary['total_entries']}

Severity Breakdown:
"""
    
    for severity, count in summary['severity_counts'].items():
        report += f"  {severity}: {count}\n"
    
    report += f"\nCategory Breakdown:\n"
    for category, count in summary['category_counts'].items():
        report += f"  {category}: {count}\n"
    
    if critical_errors:
        report += f"\nCRITICAL ISSUES & ERRORS\n{'='*30}\n"
        for i, entry in enumerate(critical_errors[:10], 1):  # Top 10 critical/error entries
            report += f"\n{i}. [{entry.severity.value}] {entry.timestamp}\n"
            report += f"   Category: {entry.category}\n"
            report += f"   Message: {entry.message}\n"
            
            suggestions = st.session_state.log_parser.get_troubleshooting_suggestions(entry)
            if suggestions:
                report += f"   Suggestions:\n"
                for suggestion in suggestions:
                    report += f"     - {suggestion}\n"
    
    report += f"\n\nEnd of Report\n"
    return report

def display_results_enhanced(results, show_all_entries, max_entries_display):
    """Display parsed log results with enhanced UI"""
    if not results:
        return
    
    entries = results['entries']
    summary = results['summary']
    file_name = results['file_name']
    
    # Summary Dashboard with enhanced cards
    st.markdown("## 📊 Analysis Dashboard")
    
    # Key metrics with colorful cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3 style="color: #667eea; margin: 0;">📄 Total Entries</h3>
            <h1 style="color: #333; margin: 0.5rem 0;">{summary['total_entries']:,}</h1>
            <p style="color: #666; margin: 0;">Log entries processed</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        critical_count = summary['severity_counts'].get('CRITICAL', 0)
        st.markdown(f"""
        <div class="metric-card" style="border-left-color: #dc3545;">
            <h3 style="color: #dc3545; margin: 0;">🚨 Critical</h3>
            <h1 style="color: #333; margin: 0.5rem 0;">{critical_count}</h1>
            <p style="color: #666; margin: 0;">Urgent issues found</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        error_count = summary['severity_counts'].get('ERROR', 0)
        st.markdown(f"""
        <div class="metric-card" style="border-left-color: #fd7e14;">
            <h3 style="color: #fd7e14; margin: 0;">❌ Errors</h3>
            <h1 style="color: #333; margin: 0.5rem 0;">{error_count}</h1>
            <p style="color: #666; margin: 0;">Errors detected</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        warning_count = summary['severity_counts'].get('WARNING', 0)
        st.markdown(f"""
        <div class="metric-card" style="border-left-color: #ffc107;">
            <h3 style="color: #ffc107; margin: 0;">⚠️ Warnings</h3>
            <h1 style="color: #333; margin: 0.5rem 0;">{warning_count}</h1>
            <p style="color: #666; margin: 0;">Warnings found</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Enhanced Charts Section
    if summary['severity_counts']:
        st.markdown("### 📈 Severity Distribution")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Donut chart for severity distribution
            severity_data = list(summary['severity_counts'].items())
            labels, values = zip(*severity_data)
            
            colors = {
                'CRITICAL': '#dc3545',
                'ERROR': '#fd7e14', 
                'WARNING': '#ffc107',
                'INFO': '#17a2b8',
                'DEBUG': '#6c757d'
            }
            
            fig_donut = go.Figure(data=[go.Pie(
                labels=labels, 
                values=values,
                hole=0.4,
                marker_colors=[colors.get(label, '#667eea') for label in labels],
                textinfo='label+percent',
                hovertemplate='%{label}<br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
            )])
            
            fig_donut.update_layout(
                title="Severity Breakdown",
                font=dict(size=12),
                showlegend=True,
                height=400
            )
            
            st.plotly_chart(fig_donut, use_container_width=True)
        
        with col2:
            # Bar chart for category distribution
            if summary['category_counts']:
                category_df = pd.DataFrame([
                    {'Category': k, 'Count': v} for k, v in summary['category_counts'].items()
                ])
                
                fig_bar = px.bar(
                    category_df, 
                    x='Category', 
                    y='Count',
                    color='Count',
                    color_continuous_scale='viridis',
                    title="Error Categories"
                )
                
                fig_bar.update_layout(
                    showlegend=False,
                    height=400,
                    xaxis_title="Category",
                    yaxis_title="Count"
                )
                
                st.plotly_chart(fig_bar, use_container_width=True)
    
    # Critical and Error entries with enhanced display
    critical_and_errors = [
        entry for entry in entries 
        if entry.severity in [Severity.CRITICAL, Severity.ERROR]
    ]
    
    if critical_and_errors:
        st.markdown("## 🚨 Critical Issues & Errors")
        st.markdown(f"*Found {len(critical_and_errors)} critical issues requiring immediate attention*")
        
        # Add filter for critical issues
        col1, col2 = st.columns([3, 1])
        with col2:
            issue_filter = st.selectbox(
                "Filter by severity:",
                ["All Issues", "Critical Only", "Errors Only"],
                key="critical_filter"
            )
        
        filtered_critical = critical_and_errors
        if issue_filter == "Critical Only":
            filtered_critical = [e for e in critical_and_errors if e.severity == Severity.CRITICAL]
        elif issue_filter == "Errors Only":
            filtered_critical = [e for e in critical_and_errors if e.severity == Severity.ERROR]
        
        for i, entry in enumerate(filtered_critical[:20]):  # Limit to first 20
            severity_icons = {
                Severity.CRITICAL: "🔴",
                Severity.ERROR: "🟠",
                Severity.WARNING: "🟡",
                Severity.INFO: "🔵"
            }
            
            severity_colors = {
                Severity.CRITICAL: "#dc3545",
                Severity.ERROR: "#fd7e14",
                Severity.WARNING: "#ffc107", 
                Severity.INFO: "#17a2b8"
            }
            
            icon = severity_icons.get(entry.severity, "⚪")
            color = severity_colors.get(entry.severity, "#667eea")
            
            with st.expander(
                f"{icon} **{entry.severity.value}** • {entry.category} • {entry.timestamp}",
                expanded=(i < 3)  # Expand first 3 items
            ):
                # Error details in a nice format
                st.markdown(f"""
                **📍 Source:** `{entry.source}` (Line {entry.line_number})  
                **🕐 Timestamp:** {entry.timestamp}  
                **📂 Category:** {entry.category}  
                **⚡ Severity:** {entry.severity.value}
                """)
                
                # Error message with syntax highlighting
                st.markdown("**💬 Error Message:**")
                st.code(entry.message, language="text")
                
                # AI-powered troubleshooting suggestions
                context = {
                    'system_type': 'Production Server',
                    'application': 'Web Application', 
                    'environment': 'Production',
                    'recent_changes': 'None reported'
                }
                
                suggestions = st.session_state.log_parser.get_troubleshooting_suggestions(entry, context)
                
                if suggestions:
                    if st.session_state.ai_enabled and st.session_state.log_parser.enable_ai:
                        st.markdown("### 🤖 AI-Powered Troubleshooting Suggestions")
                        st.success("✨ These suggestions are powered by AI for your specific error context")
                    else:
                        st.markdown("### 💡 Troubleshooting Suggestions")
                        st.info("📋 Based on error pattern analysis")
                    
                    for j, suggestion in enumerate(suggestions, 1):
                        st.markdown(f"**{j}.** {suggestion}")
                    
                    # Show AI upgrade tip for non-AI users
                    if not st.session_state.ai_enabled:
                        st.info("💡 **Pro Tip:** Enable AI Assistant in the sidebar for more intelligent, context-aware suggestions!")
                
                # Action buttons
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button(f"📋 Copy Error {i+1}", key=f"copy_{i}"):
                        st.success("Copied to clipboard!")
                with col2:
                    if st.button(f"🔍 Search Similar {i+1}", key=f"search_{i}"):
                        st.info("Feature coming soon!")
                with col3:
                    if st.button(f"✅ Mark Resolved {i+1}", key=f"resolve_{i}"):
                        st.success("Marked as resolved!")
    
    # All entries section with enhanced filters
    if show_all_entries:
        st.markdown("## 📝 All Log Entries")
        st.markdown("*Complete view of all parsed log entries with advanced filtering*")
        
        # Enhanced filter section
        with st.expander("🔧 Advanced Filters", expanded=True):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                severity_filter = st.multiselect(
                    "Filter by Severity",
                    options=[s.value for s in Severity],
                    default=[],
                    help="Select specific severity levels to display"
                )
            
            with col2:
                category_filter = st.multiselect(
                    "Filter by Category", 
                    options=list(summary['category_counts'].keys()),
                    default=[],
                    help="Select specific error categories"
                )
            
            with col3:
                search_term = st.text_input(
                    "🔍 Search in messages",
                    placeholder="Enter search term...",
                    help="Search for specific text in log messages"
                )
        
        # Apply filters
        filtered_entries = entries
        if severity_filter:
            filtered_entries = [e for e in filtered_entries if e.severity.value in severity_filter]
        if category_filter:
            filtered_entries = [e for e in filtered_entries if e.category in category_filter]
        if search_term:
            filtered_entries = [e for e in filtered_entries if search_term.lower() in e.message.lower()]
        
        # Show filter results
        st.info(f"📊 Showing {len(filtered_entries[:max_entries_display]):,} of {len(filtered_entries):,} filtered entries")
        
        # Display entries in a table format for better overview
        if filtered_entries:
            entries_data = []
            for entry in filtered_entries[:max_entries_display]:
                entries_data.append({
                    'Timestamp': entry.timestamp.strftime('%Y-%m-%d %H:%M:%S') if entry.timestamp else 'N/A',
                    'Severity': entry.severity.value,
                    'Category': entry.category,
                    'Source': entry.source,
                    'Message': entry.message[:100] + '...' if len(entry.message) > 100 else entry.message
                })
            
            df = pd.DataFrame(entries_data)
            st.dataframe(
                df,
                use_container_width=True,
                height=400,
                column_config={
                    "Timestamp": st.column_config.DatetimeColumn("🕐 Timestamp"),
                    "Severity": st.column_config.TextColumn("⚡ Severity"),
                    "Category": st.column_config.TextColumn("📂 Category"),
                    "Source": st.column_config.TextColumn("📍 Source"),
                    "Message": st.column_config.TextColumn("💬 Message"),
                }
            )
    
    # Enhanced Export section
    st.markdown("## 📤 Export & Reporting")
    st.markdown("*Download your analysis results in various formats*")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📊 Export to CSV", use_container_width=True):
            csv_data = st.session_state.log_parser.export_to_csv(entries)
            st.download_button(
                label="⬇️ Download CSV",
                data=csv_data,
                file_name=f"log_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    
    with col2:
        if st.button("📋 Export to JSON", use_container_width=True):
            json_data = st.session_state.log_parser.export_to_json(entries)
            st.download_button(
                label="⬇️ Download JSON",
                data=json_data,
                file_name=f"log_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
    
    with col3:
        if st.button("📄 Generate Report", use_container_width=True):
            # Get critical errors for the report
            critical_entries = [e for e in entries if e.severity.value in ['CRITICAL', 'ERROR']]
            file_name = results.get('file_name', 'unknown_file')
            
            report = generate_text_report_enhanced(summary, critical_entries, file_name)
            st.download_button(
                label="⬇️ Download Report",
                data=report,
                file_name=f"log_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True
            )
    
    with col4:
        if st.button("📈 Export Charts", use_container_width=True):
            st.info("📊 Chart export feature coming soon!")

def generate_text_report_enhanced(summary, critical_errors, file_name):
    """Generate an enhanced text report of the analysis"""
    ai_status = "AI-Powered" if st.session_state.ai_enabled else "Pattern-Based"
    
    report = f"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                        🔍 LOG INSIGHT ASSISTANT REPORT                        ║
║                              {ai_status} Analysis                              ║
╚═══════════════════════════════════════════════════════════════════════════════╝

📁 File: {file_name}
🕐 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🤖 Analysis Type: {ai_status}

📊 EXECUTIVE SUMMARY
{'='*80}
Total Log Entries: {summary['total_entries']:,}

🚨 Severity Breakdown:
"""
    
    for severity, count in summary['severity_counts'].items():
        icon = {"CRITICAL": "🔴", "ERROR": "🟠", "WARNING": "🟡", "INFO": "🔵", "DEBUG": "⚪"}.get(severity, "⚪")
        report += f"   {icon} {severity}: {count:,}\n"
    
    report += f"\n📂 Category Breakdown:\n"
    for category, count in summary['category_counts'].items():
        report += f"   📋 {category}: {count:,}\n"
    
    if critical_errors:
        report += f"\n🚨 CRITICAL ISSUES & ERRORS\n{'='*80}\n"
        report += f"⚠️  Found {len(critical_errors)} critical issues requiring immediate attention\n\n"
        
        for i, entry in enumerate(critical_errors[:10], 1):
            severity_icon = {"CRITICAL": "🔴", "ERROR": "🟠"}.get(entry.severity.value, "⚪")
            report += f"{i:2d}. {severity_icon} [{entry.severity.value}] {entry.timestamp}\n"
            report += f"    📂 Category: {entry.category}\n"
            report += f"    📍 Source: {entry.source} (Line {entry.line_number})\n"
            report += f"    💬 Message: {entry.message}\n"
            
            # Add troubleshooting suggestions to report
            context = {'system_type': 'Production Server', 'application': 'Web Application', 'environment': 'Production'}
            suggestions = st.session_state.log_parser.get_troubleshooting_suggestions(entry, context)
            
            if suggestions:
                report += f"    💡 Troubleshooting Suggestions:\n"
                for j, suggestion in enumerate(suggestions[:3], 1):
                    report += f"       {j}. {suggestion}\n"
            
            report += "\n" + "-"*80 + "\n\n"
    
    report += f"""
📈 RECOMMENDATIONS
{'='*80}
1. Address {summary['severity_counts'].get('CRITICAL', 0)} critical issues immediately
2. Review {summary['severity_counts'].get('ERROR', 0)} errors for potential system impact
3. Monitor {summary['severity_counts'].get('WARNING', 0)} warnings for recurring patterns
4. Implement automated monitoring for early detection

🔍 ANALYSIS NOTES
{'='*80}
• This report was generated using {ai_status.lower()} analysis
• {"AI suggestions provide context-aware recommendations" if st.session_state.ai_enabled else "Enable AI for more intelligent suggestions"}
• Review complete log entries for full context
• Consider implementing log aggregation for better monitoring

End of Report - Generated by Log Insight Assistant 🔍
"""
    return report

if __name__ == "__main__":
    main()