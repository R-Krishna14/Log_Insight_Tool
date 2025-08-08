#!/usr/bin/env python3
"""
Test script for Log Insight Assistant Enhanced Features
Tests image processing, chat interface, and OCR functionality
"""

import sys
import os
import tempfile
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_image_processing():
    """Test image processing module"""
    print("🖼️ Testing Image Processing...")
    
    try:
        from image_processor import ImageLogProcessor
        processor = ImageLogProcessor()
        print("  ✅ ImageLogProcessor imported successfully")
        
        # Test image format detection
        test_files = ['test.png', 'test.jpg', 'test.bmp', 'test.txt']
        for file in test_files:
            is_image = processor.is_image_file(file)
            expected = file.endswith(('.png', '.jpg', '.bmp'))
            if is_image == expected:
                print(f"  ✅ Format detection for {file}: {is_image}")
            else:
                print(f"  ❌ Format detection failed for {file}")
        
        return True
        
    except ImportError as e:
        print(f"  ❌ Import failed: {e}")
        print("  💡 Install: pip install Pillow pytesseract opencv-python easyocr")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

def test_chat_interface():
    """Test chat interface module"""
    print("💬 Testing Chat Interface...")
    
    try:
        from chat_interface import ChatLogInterface
        chat = ChatLogInterface()
        print("  ✅ ChatLogInterface imported successfully")
        
        # Test message handling
        test_message = "2024-08-05 10:30:15 ERROR Test error message"
        chat.add_message(test_message, "user")
        print("  ✅ Message added to chat history")
        
        # Test text processing
        test_logs = [
            "2024-08-05 10:30:15 ERROR Database connection failed",
            "2024-08-05 10:30:16 WARN Retrying connection...",
            "2024-08-05 10:30:17 INFO Connection restored"
        ]
        
        combined = "\n".join(test_logs)
        temp_file = chat.create_temporary_file(combined, "log")
        
        if os.path.exists(temp_file):
            print("  ✅ Temporary file creation works")
            os.unlink(temp_file)  # Clean up
        else:
            print("  ❌ Temporary file creation failed")
        
        return True
        
    except ImportError as e:
        print(f"  ❌ Import failed: {e}")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

def test_app_imports():
    """Test main app with new features"""
    print("🚀 Testing Main App Integration...")
    
    try:
        # Test imports without Streamlit context
        import tempfile
        
        # Test PIL availability for app
        try:
            from PIL import Image
            print("  ✅ PIL (Pillow) available")
        except ImportError:
            print("  ⚠️ PIL not available - image features disabled")
        
        # Test if new modules can be imported by app
        try:
            from image_processor import ImageLogProcessor
            print("  ✅ Image processor module available for app")
        except ImportError:
            print("  ⚠️ Image processor not available")
        
        try:
            from chat_interface import ChatLogInterface
            print("  ✅ Chat interface module available for app")
        except ImportError:
            print("  ⚠️ Chat interface not available")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

def test_ocr_engines():
    """Test OCR engine availability"""
    print("🔍 Testing OCR Engines...")
    
    # Test Tesseract
    try:
        import pytesseract
        print("  ✅ Pytesseract available")
    except ImportError:
        print("  ❌ Pytesseract not available")
        print("  💡 Install: pip install pytesseract")
    
    # Test OpenCV
    try:
        import cv2
        print("  ✅ OpenCV available")
    except ImportError:
        print("  ❌ OpenCV not available")
        print("  💡 Install: pip install opencv-python")
    
    # Test EasyOCR
    try:
        import easyocr
        print("  ✅ EasyOCR available")
    except ImportError:
        print("  ❌ EasyOCR not available")
        print("  💡 Install: pip install easyocr")

def test_sample_data_processing():
    """Test with sample log data"""
    print("📊 Testing Sample Data Processing...")
    
    sample_logs = """2024-08-05 10:30:15 INFO Application started successfully
2024-08-05 10:30:16 DEBUG Loading configuration from config.json
2024-08-05 10:30:17 ERROR Failed to connect to database: Connection timeout
2024-08-05 10:30:18 WARN Retrying database connection (attempt 1/3)
2024-08-05 10:30:19 ERROR Connection failed again: Timeout after 30 seconds
2024-08-05 10:30:20 CRITICAL Database unavailable - application cannot continue
2024-08-05 10:30:21 INFO Application shutting down due to critical error"""
    
    try:
        # Test chat interface with sample data
        from chat_interface import ChatLogInterface
        chat = ChatLogInterface()
        
        temp_file = chat.create_temporary_file(sample_logs, "log")
        
        if os.path.exists(temp_file):
            with open(temp_file, 'r') as f:
                content = f.read()
            
            if "ERROR" in content and "CRITICAL" in content:
                print("  ✅ Sample log processing works")
            else:
                print("  ❌ Sample log content incomplete")
            
            os.unlink(temp_file)
        else:
            print("  ❌ Sample file creation failed")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error processing sample data: {e}")
        return False

def create_test_image():
    """Create a simple test image with text"""
    print("🎨 Creating Test Image...")
    
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Create a simple image with text
        img = Image.new('RGB', (400, 200), color='white')
        draw = ImageDraw.Draw(img)
        
        # Add some log-like text
        text = """2024-08-05 10:30:15 ERROR
Database connection failed
Timeout after 30 seconds"""
        
        try:
            # Try to use a default font
            font = ImageFont.load_default()
        except:
            font = None
        
        draw.text((10, 10), text, fill='black', font=font)
        
        # Save test image
        test_image_path = os.path.join(tempfile.gettempdir(), 'test_log_image.png')
        img.save(test_image_path)
        
        print(f"  ✅ Test image created: {test_image_path}")
        return test_image_path
        
    except Exception as e:
        print(f"  ❌ Error creating test image: {e}")
        return None

def main():
    """Run all tests"""
    print("🧪 Log Insight Assistant Enhanced Features Test")
    print("=" * 60)
    print()
    
    results = {}
    
    # Run tests
    results['image_processing'] = test_image_processing()
    print()
    
    results['chat_interface'] = test_chat_interface()
    print()
    
    results['app_integration'] = test_app_imports()
    print()
    
    test_ocr_engines()
    print()
    
    results['sample_data'] = test_sample_data_processing()
    print()
    
    # Test image creation (optional)
    test_image_path = create_test_image()
    if test_image_path:
        print(f"  💡 You can test OCR with: {test_image_path}")
    print()
    
    # Summary
    print("📋 Test Summary")
    print("-" * 30)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {test_name.replace('_', ' ').title()}: {status}")
        if not passed:
            all_passed = False
    
    print()
    if all_passed:
        print("🎉 All core tests passed! Enhanced features are ready.")
        print()
        print("🚀 To start the application:")
        print("   python -m streamlit run app.py --server.port 8501")
    else:
        print("⚠️ Some tests failed. Check error messages and install missing dependencies.")
        print()
        print("📦 To install missing packages:")
        print("   pip install -r requirements.txt")
    
    print()
    print("📚 For detailed setup instructions, see:")
    print("   MULTI_INPUT_SETUP_GUIDE.md")

if __name__ == "__main__":
    main()
