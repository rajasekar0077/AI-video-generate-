from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from config import Config
from video_generator import VideoGenerator
from utils import ensure_output_dir, validate_prompt, format_response
import os

# Get absolute path to frontend directory
FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='')
CORS(app, origins=Config.CORS_ORIGINS)

# Initialize video generator
generator = VideoGenerator()

# Ensure output directory exists
ensure_output_dir()

@app.route('/')
def index():
    """Serve main HTML file"""
    return send_file(os.path.join(FRONTEND_DIR, 'index.html'))

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'RS AI Video Generator',
        'version': '1.0.0'
    })

@app.route('/api/generate', methods=['POST'])
def generate_video():
    """
    Generate video from text prompt
    
    Request body:
    {
        "prompt": "string - description of video to generate",
        "provider": "string - 'runway' or 'animatediff' (default: runway)",
        "duration": "int - video duration in seconds (optional, default: 5)"
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return format_response(False, "Request body is required", status_code=400)
        
        prompt = data.get('prompt', '').strip()
        provider = data.get('provider', 'runway').lower()
        duration = int(data.get('duration', 5))
        model = data.get('model', 'gen4.5')  # Default to gen4.5
        
        # Validate prompt
        is_valid, validation_msg = validate_prompt(prompt)
        if not is_valid:
            return format_response(False, validation_msg, status_code=400)
        
        # Validate duration
        if duration < 1 or duration > Config.MAX_VIDEO_LENGTH:
            return format_response(
                False, 
                f"Duration must be between 1 and {Config.MAX_VIDEO_LENGTH} seconds",
                status_code=400
            )
        
        # Generate video based on provider
        try:
            if provider == 'runway':
                if not Config.RUNWAY_API_KEY:
                    return format_response(
                        False,
                        "RunwayML API key not configured. Please add RUNWAY_API_KEY to your .env file",
                        status_code=500
                    )
                result = generator.generate_with_runway(prompt, duration, model)
            elif provider == 'animatediff':
                result = generator.generate_with_animatediff(prompt, duration)
            else:
                return format_response(
                    False,
                    f"Unknown provider: {provider}. Use 'runway' or 'animatediff'",
                    status_code=400
                )
            
            if result['success']:
                return format_response(True, result['message'], result, status_code=202)
            else:
                return format_response(False, result['message'], result, status_code=500)
        
        except Exception as e:
            print(f"[ERROR] Exception during video generation: {str(e)}")
            import traceback
            print(traceback.format_exc())
            return format_response(False, f"Error during generation: {str(e)}", status_code=500)
            
    except ValueError as e:
        return format_response(False, f"Invalid input: {str(e)}", status_code=400)
    except Exception as e:
        print(f"[ERROR] Unexpected error in generate_video: {str(e)}")
        import traceback
        print(traceback.format_exc())
        return format_response(False, f"Server error: {str(e)}", status_code=500)

@app.route('/api/status/<job_id>', methods=['GET'])
def check_status(job_id):
    """Check status of a video generation job"""
    try:
        result = generator.check_status(job_id)
        
        if result['success']:
            return format_response(True, "Status retrieved", result)
        else:
            return format_response(False, result['message'], status_code=404)
            
    except Exception as e:
        return format_response(False, f"Server error: {str(e)}", status_code=500)

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get configuration info"""
    config_data = {
        'max_video_length': Config.MAX_VIDEO_LENGTH,
        'video_width': Config.VIDEO_WIDTH,
        'video_height': Config.VIDEO_HEIGHT,
        'fps': Config.FPS,
        'supported_providers': ['runway', 'animatediff']
    }
    return format_response(True, "Configuration retrieved", config_data)

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return format_response(False, "Endpoint not found", status_code=404)

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return format_response(False, "Internal server error", status_code=500)

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=Config.DEBUG,
        threaded=True
    )
