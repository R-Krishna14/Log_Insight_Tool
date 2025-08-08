"""
Chat Interface Module for Log Insight Assistant
Provides a chat-like interface for users to paste or type log entries directly
"""

import streamlit as st
import tempfile
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

class ChatLogInterface:
    """Chat-like interface for log input and interaction"""
    
    def __init__(self):
        self.max_message_length = 10000
        self.max_chat_history = 50
        
        # Initialize chat history in session state
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'chat_logs' not in st.session_state:
            st.session_state.chat_logs = []
    
    def add_message(self, message: str, sender: str = "user", timestamp: Optional[datetime] = None):
        """Add a message to chat history"""
        if timestamp is None:
            timestamp = datetime.now()
        
        message_data = {
            'message': message,
            'sender': sender,
            'timestamp': timestamp,
            'id': len(st.session_state.chat_history)
        }
        
        st.session_state.chat_history.append(message_data)
        
        # Limit chat history size
        if len(st.session_state.chat_history) > self.max_chat_history:
            st.session_state.chat_history = st.session_state.chat_history[-self.max_chat_history:]
    
    def create_chat_interface(self) -> Optional[str]:
        """
        Create the chat interface for log input
        
        Returns:
            String containing the log content if submitted, None otherwise
        """
        st.markdown("### 💬 Chat-Based Log Input")
        st.markdown("Paste your log entries below or type them directly:")
        
        # Chat input methods
        input_method = st.radio(
            "Input Method:",
            ["📝 Text Area", "💬 Chat Messages", "📋 Paste from Clipboard"],
            horizontal=True
        )
        
        log_content = None
        
        if input_method == "📝 Text Area":
            log_content = self._create_text_area_input()
        elif input_method == "💬 Chat Messages":
            log_content = self._create_chat_messages_input()
        elif input_method == "📋 Paste from Clipboard":
            log_content = self._create_clipboard_input()
        
        return log_content
    
    def _create_text_area_input(self) -> Optional[str]:
        """Create a simple text area for log input"""
        
        # Sample log examples
        with st.expander("📖 See Log Format Examples"):
            st.code("""
# Example 1: Application Logs
2024-08-05 10:30:15 ERROR [DatabaseConnection] Connection failed: Timeout after 30s
2024-08-05 10:30:16 WARN  [DatabaseConnection] Retrying connection (attempt 2/3)
2024-08-05 10:30:45 ERROR [DatabaseConnection] Max retries exceeded

# Example 2: Web Server Logs
127.0.0.1 - - [05/Aug/2024:10:30:15 +0000] "GET /api/users HTTP/1.1" 500 1234
127.0.0.1 - - [05/Aug/2024:10:30:16 +0000] "POST /api/login HTTP/1.1" 200 456

# Example 3: System Logs
Aug 05 10:30:15 server01 kernel: Out of memory: Kill process 1234 (java)
Aug 05 10:30:16 server01 systemd: Service nginx.service failed to start
            """, language="log")
        
        # Text area for input
        log_text = st.text_area(
            "Enter your log entries:",
            height=300,
            placeholder="Paste your log entries here...\n\nSupported formats:\n- Standard application logs\n- Web server logs\n- System logs\n- JSON formatted logs\n- Custom format logs",
            help="You can paste logs from any source. The system will auto-detect the format."
        )
        
        # Processing options
        col1, col2 = st.columns(2)
        
        with col1:
            auto_detect = st.checkbox("🔍 Auto-detect log format", value=True)
            include_metadata = st.checkbox("📊 Include parsing metadata", value=True)
        
        with col2:
            preserve_formatting = st.checkbox("📐 Preserve original formatting", value=True)
            timestamp_parsing = st.checkbox("⏰ Parse timestamps", value=True)
        
        # Submit button
        if st.button("🚀 Analyze Log Text", type="primary"):
            if log_text.strip():
                # Add to chat history
                self.add_message(f"Submitted log text ({len(log_text)} characters)", "user")
                self.add_message("✅ Log text received and ready for analysis", "assistant")
                
                return log_text.strip()
            else:
                st.warning("⚠️ Please enter some log content to analyze")
        
        return None
    
    def _create_chat_messages_input(self) -> Optional[str]:
        """Create a chat-like interface for incremental log input"""
        
        st.markdown("💡 **Tip:** Add log entries one by one, then process them all together")
        
        # Display chat history
        if st.session_state.chat_history:
            st.markdown("#### 📜 Chat History")
            
            for msg in st.session_state.chat_history[-10:]:  # Show last 10 messages
                timestamp_str = msg['timestamp'].strftime("%H:%M:%S")
                
                if msg['sender'] == 'user':
                    st.markdown(f"""
                    <div style="background-color: #e3f2fd; padding: 10px; border-radius: 10px; margin: 5px 0;">
                        <strong>You</strong> <small>({timestamp_str})</small><br>
                        {msg['message'][:200]}{'...' if len(msg['message']) > 200 else ''}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="background-color: #f3e5f5; padding: 10px; border-radius: 10px; margin: 5px 0;">
                        <strong>Assistant</strong> <small>({timestamp_str})</small><br>
                        {msg['message']}
                    </div>
                    """, unsafe_allow_html=True)
        
        # Chat input
        st.markdown("#### ✍️ Add Log Entry")
        
        # Input options
        input_type = st.selectbox(
            "Entry Type:",
            ["📄 Log Line", "📦 Log Block", "🔗 Error Trace", "📋 Full Paste"]
        )
        
        if input_type == "📄 Log Line":
            user_input = st.text_input("Enter a single log line:", placeholder="2024-08-05 10:30:15 ERROR Something went wrong...")
        elif input_type == "📦 Log Block":
            user_input = st.text_area("Enter multiple log lines:", height=150, placeholder="Multiple related log lines...")
        elif input_type == "🔗 Error Trace":
            user_input = st.text_area("Enter error stack trace:", height=200, placeholder="Stack trace or error details...")
        else:  # Full Paste
            user_input = st.text_area("Paste complete log content:", height=250, placeholder="Complete log file content...")
        
        # Buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("➕ Add Entry"):
                if user_input.strip():
                    self.add_message(user_input.strip(), "user")
                    st.session_state.chat_logs.append(user_input.strip())
                    self.add_message(f"✅ Added log entry ({len(user_input)} chars)", "assistant")
                    st.rerun()
                else:
                    st.warning("⚠️ Please enter some content")
        
        with col2:
            if st.button("🗑️ Clear Chat"):
                st.session_state.chat_history = []
                st.session_state.chat_logs = []
                st.rerun()
        
        with col3:
            if st.button("🚀 Analyze All", type="primary"):
                if st.session_state.chat_logs:
                    combined_logs = "\n".join(st.session_state.chat_logs)
                    self.add_message(f"🔍 Starting analysis of {len(st.session_state.chat_logs)} log entries", "assistant")
                    return combined_logs
                else:
                    st.warning("⚠️ No log entries to analyze")
        
        # Show current log count
        if st.session_state.chat_logs:
            st.info(f"📊 Current log entries: {len(st.session_state.chat_logs)} | Total characters: {sum(len(log) for log in st.session_state.chat_logs)}")
        
        return None
    
    def _create_clipboard_input(self) -> Optional[str]:
        """Create a clipboard-based input interface"""
        
        st.markdown("📋 **Clipboard Input**: Copy logs from any source and paste them here")
        
        # Quick paste area
        st.markdown("#### 🚀 Quick Paste")
        clipboard_text = st.text_area(
            "Paste from clipboard (Ctrl+V):",
            height=200,
            placeholder="1. Copy log content from any source (terminal, file, browser, etc.)\n2. Paste here with Ctrl+V\n3. Click 'Process Clipboard Content'",
            help="This works great for copying logs from terminals, web interfaces, or other applications"
        )
        
        # Processing options
        st.markdown("#### ⚙️ Processing Options")
        col1, col2 = st.columns(2)
        
        with col1:
            clean_whitespace = st.checkbox("🧹 Clean extra whitespace", value=True)
            remove_empty_lines = st.checkbox("📝 Remove empty lines", value=True)
        
        with col2:
            auto_format = st.checkbox("🎨 Auto-format logs", value=True)
            detect_timestamps = st.checkbox("⏰ Detect timestamps", value=True)
        
        # Preview processed content
        if clipboard_text.strip():
            processed_text = clipboard_text
            
            if clean_whitespace:
                processed_text = "\n".join(line.strip() for line in processed_text.split("\n"))
            
            if remove_empty_lines:
                processed_text = "\n".join(line for line in processed_text.split("\n") if line.strip())
            
            st.markdown("#### 👀 Preview")
            preview_lines = processed_text.split("\n")[:10]
            st.code("\n".join(preview_lines) + ("\n... (truncated)" if len(processed_text.split("\n")) > 10 else ""), language="log")
            
            st.info(f"📊 Lines: {len(processed_text.split('\n'))} | Characters: {len(processed_text)}")
        
        # Process button
        if st.button("🚀 Process Clipboard Content", type="primary"):
            if clipboard_text.strip():
                # Apply processing options
                final_text = clipboard_text
                
                if clean_whitespace:
                    final_text = "\n".join(line.strip() for line in final_text.split("\n"))
                
                if remove_empty_lines:
                    final_text = "\n".join(line for line in final_text.split("\n") if line.strip())
                
                # Add to chat history
                self.add_message(f"📋 Processed clipboard content ({len(final_text)} characters)", "user")
                self.add_message("✅ Clipboard content processed and ready for analysis", "assistant")
                
                return final_text
            else:
                st.warning("⚠️ Please paste some content first")
        
        return None
    
    def create_temporary_file(self, content: str, file_type: str = "txt") -> str:
        """
        Create a temporary file from chat content
        
        Args:
            content: Log content from chat
            file_type: File extension (txt, log, json)
        
        Returns:
            Path to temporary file
        """
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix=f'.{file_type}', encoding='utf-8') as tmp_file:
            tmp_file.write(content)
            return tmp_file.name
    
    def format_chat_summary(self) -> str:
        """Generate a summary of the current chat session"""
        total_messages = len(st.session_state.chat_history)
        total_logs = len(st.session_state.chat_logs)
        total_chars = sum(len(log) for log in st.session_state.chat_logs)
        
        return f"""
        **Chat Session Summary:**
        - 💬 Total Messages: {total_messages}
        - 📄 Log Entries: {total_logs}
        - 📊 Total Characters: {total_chars:,}
        - ⏰ Session Duration: Active
        """
    
    def export_chat_logs(self) -> str:
        """Export all chat logs as a single formatted string"""
        if not st.session_state.chat_logs:
            return ""
        
        header = f"# Chat Session Log Export\n# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n# Total Entries: {len(st.session_state.chat_logs)}\n\n"
        
        formatted_logs = []
        for i, log in enumerate(st.session_state.chat_logs, 1):
            formatted_logs.append(f"# ===== Entry {i} =====\n{log}\n")
        
        return header + "\n".join(formatted_logs)
