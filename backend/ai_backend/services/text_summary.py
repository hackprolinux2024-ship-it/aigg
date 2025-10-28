from transformers import pipeline
import os
import magic
import docx
import PyPDF2
from pathlib import Path

class TextSummaryService:
    def __init__(self):
        self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
        self.temp_dir = Path('media/temp')
        os.makedirs(self.temp_dir, exist_ok=True)

    def extract_text_from_file(self, file_path):
        """Extract text from various file formats."""
        mime_type = magic.from_file(str(file_path), mime=True)

        if 'text/plain' in mime_type:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        
        elif 'application/pdf' in mime_type:
            text = ""
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text

        elif 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' in mime_type:
            doc = docx.Document(file_path)
            return "\n".join([paragraph.text for paragraph in doc.paragraphs])

        else:
            raise ValueError(f"Unsupported file format: {mime_type}")

    def chunk_text(self, text, max_length=1024):
        """Split text into chunks that fit within model's maximum length."""
        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0

        for word in words:
            if current_length + len(word) + 1 > max_length:
                chunks.append(" ".join(current_chunk))
                current_chunk = [word]
                current_length = len(word)
            else:
                current_chunk.append(word)
                current_length += len(word) + 1

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks

    def summarize_text(self, text):
        """Summarize text directly."""
        try:
            # Split text into chunks if needed
            chunks = self.chunk_text(text)
            summaries = []

            for chunk in chunks:
                summary = self.summarizer(chunk, max_length=130, min_length=30, do_sample=False)
                summaries.append(summary[0]['summary_text'])

            final_summary = " ".join(summaries)

            return {
                'success': True,
                'summary': final_summary,
                'original_text': text,
                'reduction_ratio': len(final_summary) / len(text)
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'summary': None,
                'original_text': text
            }

    def summarize_document(self, file_path):
        """Summarize text from a document file."""
        try:
            # Extract text from document
            text = self.extract_text_from_file(file_path)
            return self.summarize_text(text)

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'summary': None,
                'original_text': None
            }