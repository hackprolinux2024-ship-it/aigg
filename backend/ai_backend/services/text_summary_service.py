from transformers import pipeline

def summarize_text(text, max_length=130, min_length=30):
    try:
        # Initialize the summarization pipeline
        summarizer = pipeline("summarization")
        
        # Generate summary
        summary = summarizer(text, max_length=max_length, min_length=min_length, do_sample=False)
        
        return {
            'success': True,
            'summary': summary[0]['summary_text']
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }