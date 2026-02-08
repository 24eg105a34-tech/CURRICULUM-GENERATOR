import ollama
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

import json

def generate_curriculum(course, level, domain, duration, model='llama3'):
    """
    Generates a curriculum using Ollama.
    Returns a list of topics.
    """
    prompt = f"""
    Create a {duration}-week curriculum for a "{course}" course.
    Level: {level}
    Domain: {domain}
    
    Provide EXACTLY {duration} topics, one for each week.
    Output ONLY a JSON array of strings, like this:
    ["Week 1: Topic", "Week 2: Topic", ...]
    Do not include any other text or markdown formatting.
    """
    
    try:
        logger.info(f"Generating curriculum for {course} ({duration} weeks)...")
        response = ollama.chat(model=model, messages=[
            {
                'role': 'user',
                'content': prompt,
            },
        ])
        content = response['message']['content']
        
        # specific cleanup for potential markdown code blocks
        content = content.replace('```json', '').replace('```', '').strip()
        
        try:
            topics = json.loads(content)
            if isinstance(topics, list):
                return topics
            else:
                logger.warning("Ollama returned valid JSON but not a list. Fallback to raw text.")
                return [content] # Fallback
        except json.JSONDecodeError:
             logger.warning("Ollama did not return valid JSON. Attempting to parse lines.")
             # Fallback parsing: split by newlines and clean up
             lines = [line.strip() for line in content.split('\n') if line.strip()]
             return lines[:int(duration)]

    except Exception as e:
        logger.error(f"Error communicating with Ollama: {e}")
        return [f"Error generating curriculum: {str(e)}"]
