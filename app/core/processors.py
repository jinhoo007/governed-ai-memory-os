import os
import logging
from typing import Optional
from PIL import Image
import PyPDF2
import io
import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

class FileProcessor:
    @staticmethod
    def extract_text_from_pdf(file_bytes: bytes) -> str:
        """Extracts text from a PDF file."""
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting PDF text: {str(e)}")
            return ""

    @staticmethod
    def extract_text_from_image(file_bytes: bytes) -> str:
        """Extracts text from an image (Placeholder for OCR)."""
        return "Image processing requested. [Feature note: In production, this uses Tesseract or Vision LLM]"

    @staticmethod
    async def extract_from_url(url: str) -> str:
        """Scrapes text content from a real-world URL."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url, follow_redirects=True)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                
                text = soup.get_text(separator=' ')
                # Clean up whitespace
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                text = '\n'.join(chunk for chunk in chunks if chunk)
                
                return text
        except Exception as e:
            logger.error(f"Error scraping URL {url}: {str(e)}")
            return ""

file_processor = FileProcessor()
