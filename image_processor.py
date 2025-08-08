"""
Image Processing Module for Log Insight Assistant
Handles OCR extraction from images (screenshots, photos) of log files
"""

import os
import tempfile
import base64
from typing import Optional, Tuple, List, Dict, Any
import logging

try:
    from PIL import Image, ImageEnhance, ImageFilter
    import pytesseract
    import cv2
    import numpy as np
    import easyocr
    PIL_AVAILABLE = True
except ImportError as e:
    PIL_AVAILABLE = False
    logging.warning(f"Image processing libraries not available: {e}")

class ImageLogProcessor:
    """Process images containing log text using OCR"""
    
    def __init__(self):
        self.ocr_engine = "auto"  # auto, tesseract, easyocr
        self.confidence_threshold = 0.5
        self.supported_formats = ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.webp']
        
        # Initialize EasyOCR reader if available
        self.easyocr_reader = None
        if PIL_AVAILABLE:
            try:
                self.easyocr_reader = easyocr.Reader(['en'])
            except Exception as e:
                logging.warning(f"EasyOCR initialization failed: {e}")
    
    def is_image_file(self, filename: str) -> bool:
        """Check if file is a supported image format"""
        return any(filename.lower().endswith(ext) for ext in self.supported_formats)
    
    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """Preprocess image for better OCR results"""
        try:
            # Convert to grayscale
            if image.mode != 'L':
                image = image.convert('L')
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(2.0)
            
            # Enhance sharpness
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(2.0)
            
            # Apply slight blur to reduce noise
            image = image.filter(ImageFilter.MedianFilter(size=3))
            
            return image
            
        except Exception as e:
            logging.error(f"Image preprocessing failed: {e}")
            return image
    
    def extract_text_tesseract(self, image_path: str) -> Tuple[str, float]:
        """Extract text using Tesseract OCR"""
        try:
            # Load and preprocess image
            image = Image.open(image_path)
            processed_image = self.preprocess_image(image)
            
            # Configure Tesseract for log text
            custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~ \t\n'
            
            # Extract text with confidence
            data = pytesseract.image_to_data(processed_image, config=custom_config, output_type=pytesseract.Output.DICT)
            
            # Filter by confidence and reconstruct text
            text_parts = []
            confidences = []
            
            for i, conf in enumerate(data['conf']):
                if int(conf) > self.confidence_threshold * 100:
                    text = data['text'][i].strip()
                    if text:
                        text_parts.append(text)
                        confidences.append(int(conf))
            
            extracted_text = ' '.join(text_parts)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return extracted_text, avg_confidence / 100
            
        except Exception as e:
            logging.error(f"Tesseract OCR failed: {e}")
            return "", 0.0
    
    def extract_text_easyocr(self, image_path: str) -> Tuple[str, float]:
        """Extract text using EasyOCR"""
        try:
            if not self.easyocr_reader:
                return "", 0.0
            
            # Read text from image
            results = self.easyocr_reader.readtext(image_path)
            
            # Extract text and calculate average confidence
            text_parts = []
            confidences = []
            
            for (bbox, text, confidence) in results:
                if confidence > self.confidence_threshold:
                    text_parts.append(text.strip())
                    confidences.append(confidence)
            
            extracted_text = ' '.join(text_parts)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return extracted_text, avg_confidence
            
        except Exception as e:
            logging.error(f"EasyOCR failed: {e}")
            return "", 0.0
    
    def extract_text_opencv(self, image_path: str) -> Tuple[str, float]:
        """Extract text using OpenCV preprocessing + Tesseract"""
        try:
            # Load image with OpenCV
            img = cv2.imread(image_path)
            if img is None:
                return "", 0.0
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
            
            # Noise removal
            kernel = np.ones((1, 1), np.uint8)
            thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            thresh = cv2.medianBlur(thresh, 3)
            
            # Save preprocessed image temporarily
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                cv2.imwrite(tmp_file.name, thresh)
                temp_path = tmp_file.name
            
            try:
                # Use Tesseract on preprocessed image
                text, confidence = self.extract_text_tesseract(temp_path)
                return text, confidence
            finally:
                # Clean up temp file
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                    
        except Exception as e:
            logging.error(f"OpenCV preprocessing failed: {e}")
            return "", 0.0
    
    def extract_text_from_image(self, image_path: str, engine: str = "auto") -> Dict[str, Any]:
        """
        Extract text from image using specified OCR engine
        
        Args:
            image_path: Path to image file
            engine: OCR engine to use ('tesseract', 'easyocr', 'opencv', 'auto')
        
        Returns:
            Dictionary with extracted text, confidence, engine used, and metadata
        """
        if not PIL_AVAILABLE:
            return {
                'success': False,
                'error': 'Image processing libraries not available. Please install Pillow, pytesseract, opencv-python, and easyocr.',
                'text': '',
                'confidence': 0.0,
                'engine': 'none'
            }
        
        if not os.path.exists(image_path):
            return {
                'success': False,
                'error': f'Image file not found: {image_path}',
                'text': '',
                'confidence': 0.0,
                'engine': 'none'
            }
        
        results = []
        engines_tried = []
        
        # Determine which engines to try
        if engine == "auto":
            engines_to_try = ["easyocr", "opencv", "tesseract"]
        else:
            engines_to_try = [engine]
        
        # Try each engine
        for eng in engines_to_try:
            try:
                if eng == "tesseract":
                    text, confidence = self.extract_text_tesseract(image_path)
                elif eng == "easyocr" and self.easyocr_reader:
                    text, confidence = self.extract_text_easyocr(image_path)
                elif eng == "opencv":
                    text, confidence = self.extract_text_opencv(image_path)
                else:
                    continue
                
                engines_tried.append(eng)
                results.append({
                    'engine': eng,
                    'text': text,
                    'confidence': confidence,
                    'word_count': len(text.split()) if text else 0
                })
                
                # If we get good results, we can stop
                if confidence > 0.8 and len(text.split()) > 10:
                    break
                    
            except Exception as e:
                logging.warning(f"OCR engine {eng} failed: {e}")
                continue
        
        if not results:
            return {
                'success': False,
                'error': 'All OCR engines failed to extract text',
                'text': '',
                'confidence': 0.0,
                'engine': 'none'
            }
        
        # Select best result based on confidence and word count
        best_result = max(results, key=lambda x: x['confidence'] * min(x['word_count'], 100))
        
        return {
            'success': True,
            'text': best_result['text'],
            'confidence': best_result['confidence'],
            'engine': best_result['engine'],
            'all_results': results,
            'engines_tried': engines_tried,
            'word_count': best_result['word_count']
        }
    
    def process_uploaded_image(self, uploaded_file) -> Dict[str, Any]:
        """
        Process an uploaded image file from Streamlit
        
        Args:
            uploaded_file: Streamlit UploadedFile object
        
        Returns:
            Dictionary with processing results
        """
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                temp_path = tmp_file.name
            
            try:
                # Extract text from image
                result = self.extract_text_from_image(temp_path)
                
                # Add file metadata
                result['filename'] = uploaded_file.name
                result['file_size'] = uploaded_file.size
                
                return result
                
            finally:
                # Clean up temp file
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                    
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to process image: {str(e)}',
                'text': '',
                'confidence': 0.0,
                'engine': 'none'
            }
    
    def get_image_info(self, image_path: str) -> Dict[str, Any]:
        """Get basic information about an image file"""
        try:
            with Image.open(image_path) as img:
                return {
                    'width': img.width,
                    'height': img.height,
                    'mode': img.mode,
                    'format': img.format,
                    'size_bytes': os.path.getsize(image_path)
                }
        except Exception as e:
            return {'error': str(e)}
