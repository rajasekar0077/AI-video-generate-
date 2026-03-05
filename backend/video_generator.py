import requests
import os
from config import Config
from utils import generate_job_id, save_job_metadata
import json

class VideoGenerator:
    """Main video generation class"""
    
    def __init__(self):
        self.runway_api_key = Config.RUNWAY_API_KEY
        self.runway_api_url = "https://api.dev.runwayml.com/v1"
        self.output_dir = Config.OUTPUT_DIR
        
    def generate_with_runway(self, prompt, duration=5, model='gen4.5'):
        """
        Generate video using RunwayML API
        
        Args:
            prompt (str): Text description of video to generate
            duration (int): Video duration in seconds (default: 5)
            model (str): Model variant to use (default: gen4.5)
            
        Returns:
            dict: Job information with status and video URL
        """
        job_id = generate_job_id()
        
        try:
            if not self.runway_api_key:
                return {
                    'success': False,
                    'status': 'failed',
                    'message': 'RunwayML API key is not configured',
                    'job_id': job_id
                }
            
            # Prepare request for RunwayML
            headers = {
                'Authorization': f'Bearer {self.runway_api_key}',
                'Content-Type': 'application/json',
                'X-Runway-Version': '2024-11-06'
            }
            
            payload = {
                'promptText': prompt,
                'model': model,
                'duration': min(duration, Config.MAX_VIDEO_LENGTH),
                'width': Config.VIDEO_WIDTH,
                'height': Config.VIDEO_HEIGHT,
                'fps': Config.FPS
            }
            
            print(f"[DEBUG] Calling RunwayML API with payload: {payload}")
            
            # Call RunwayML API - Using text_to_video endpoint
            response = requests.post(
                f'{self.runway_api_url}/text_to_video',
                json=payload,
                headers=headers,
                timeout=30
            )
            
            print(f"[DEBUG] RunwayML Response Status: {response.status_code}")
            print(f"[DEBUG] RunwayML Response: {response.text}")
            
            if response.status_code in [200, 201]:
                result = response.json()
                
                # Save metadata
                metadata = {
                    'job_id': job_id,
                    'prompt': prompt,
                    'provider': 'RunwayML',
                    'duration': duration,
                    'status': 'processing',
                    'runway_task_id': result.get('taskId') or result.get('id'),
                    'created_at': generate_job_id()
                }
                
                save_job_metadata(job_id, metadata)
                
                return {
                    'success': True,
                    'job_id': job_id,
                    'status': 'processing',
                    'message': 'Video generation started',
                    'provider': 'RunwayML',
                    'task_id': result.get('taskId') or result.get('id')
                }
            elif response.status_code == 401:
                return {
                    'success': False,
                    'status': 'failed',
                    'message': 'RunwayML API key is invalid or expired. Please check your API key in the .env file.',
                    'job_id': job_id
                }
            else:
                try:
                    error_data = response.json()
                    error_msg = error_data.get('message', error_data.get('error', 'Unknown error'))
                except:
                    error_msg = response.text
                    
                return {
                    'success': False,
                    'status': 'failed',
                    'message': f'RunwayML API error ({response.status_code}): {error_msg}',
                    'job_id': job_id
                }
                
        except requests.exceptions.Timeout:
            return {
                'success': False,
                'status': 'failed',
                'message': 'Request to RunwayML API timed out. Please try again.',
                'job_id': job_id
            }
        except requests.exceptions.ConnectionError:
            return {
                'success': False,
                'status': 'failed',
                'message': 'Failed to connect to RunwayML API. Please check your internet connection.',
                'job_id': job_id
            }
        except Exception as e:
            print(f"[ERROR] Exception in generate_with_runway: {str(e)}")
            return {
                'success': False,
                'status': 'failed',
                'message': f'Error: {str(e)}',
                'job_id': job_id
            }
    
    def generate_with_animatediff(self, prompt, duration=5):
        """
        Generate video using AnimateDiff (local or via API)
        
        Args:
            prompt (str): Text description of video to generate
            duration (int): Video duration in seconds
            
        Returns:
            dict: Job information with status
        """
        job_id = generate_job_id()
        
        try:
            # This is a placeholder for AnimateDiff integration
            # You can expand this with actual AnimateDiff implementation
            
            metadata = {
                'job_id': job_id,
                'prompt': prompt,
                'provider': 'AnimateDiff',
                'duration': duration,
                'status': 'processing',
                'created_at': generate_job_id()
            }
            
            save_job_metadata(job_id, metadata)
            
            return {
                'success': True,
                'job_id': job_id,
                'status': 'processing',
                'message': 'AnimateDiff video generation started',
                'provider': 'AnimateDiff'
            }
            
        except Exception as e:
            return {
                'success': False,
                'status': 'failed',
                'message': f'Error: {str(e)}',
                'job_id': job_id
            }
    
    def check_status(self, job_id):
        """Check the status of a video generation job"""
        metadata_path = os.path.join(self.output_dir, f'{job_id}_metadata.json')
        
        if not os.path.exists(metadata_path):
            return {
                'success': False,
                'message': 'Job not found',
                'job_id': job_id
            }
        
        try:
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
            
            return {
                'success': True,
                'job_id': job_id,
                'status': metadata.get('status', 'unknown'),
                'provider': metadata.get('provider'),
                'prompt': metadata.get('prompt'),
                'created_at': metadata.get('created_at')
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Error reading job status: {str(e)}',
                'job_id': job_id
            }
