import os
import json
from datetime import datetime
from config import Config

def ensure_output_dir():
    """Ensure output directory exists"""
    os.makedirs(Config.OUTPUT_DIR, exist_ok=True)

def generate_job_id():
    """Generate unique job ID"""
    return datetime.now().strftime('%Y%m%d_%H%M%S')

def save_job_metadata(job_id, metadata):
    """Save job metadata to JSON file"""
    ensure_output_dir()
    metadata_path = os.path.join(Config.OUTPUT_DIR, f'{job_id}_metadata.json')
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    return metadata_path

def get_job_metadata(job_id):
    """Retrieve job metadata"""
    metadata_path = os.path.join(Config.OUTPUT_DIR, f'{job_id}_metadata.json')
    if os.path.exists(metadata_path):
        with open(metadata_path, 'r') as f:
            return json.load(f)
    return None

def validate_prompt(prompt):
    """Validate text prompt"""
    if not prompt or not isinstance(prompt, str):
        return False, "Prompt must be a non-empty string"
    
    if len(prompt) < 5:
        return False, "Prompt must be at least 5 characters long"
    
    if len(prompt) > 1000:
        return False, "Prompt must be less than 1000 characters"
    
    return True, "Valid"

def format_response(success, message, data=None, status_code=200):
    """Format API response"""
    response = {
        'success': success,
        'message': message,
        'data': data,
        'timestamp': datetime.now().isoformat()
    }
    return response, status_code
