print("🧪 Testing Enhanced Log Insight Assistant Features")
print("=" * 50)

# Test 1: Image Processor
try:
    from image_processor import ImageLogProcessor
    processor = ImageLogProcessor()
    print("✅ Image Processing: Module loaded successfully")
    print(f"   Supported formats: {processor.supported_formats}")
except Exception as e:
    print(f"❌ Image Processing: {e}")

# Test 2: Chat Interface
try:
    from chat_interface import ChatLogInterface
    chat = ChatLogInterface()
    print("✅ Chat Interface: Module loaded successfully")
except Exception as e:
    print(f"❌ Chat Interface: {e}")

# Test 3: Check dependencies
print("\n📦 Dependency Check:")

dependencies = [
    ("Pillow", "PIL"),
    ("pytesseract", "pytesseract"),
    ("opencv-python", "cv2"),
    ("easyocr", "easyocr"),
    ("streamlit", "streamlit")
]

for name, module in dependencies:
    try:
        __import__(module)
        print(f"✅ {name}: Available")
    except ImportError:
        print(f"❌ {name}: Missing (install with: pip install {name})")

print("\n🎯 Summary:")
print("- Basic chat interface should work")
print("- Image processing requires additional packages")
print("- Install missing dependencies for full functionality")
