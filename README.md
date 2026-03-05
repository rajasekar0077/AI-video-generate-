# RS AI - Video Generator

A powerful web application for generating videos from text prompts using AI providers like RunwayML and AnimateDiff.

## 🎯 Features

- **Multi-Provider Support**: Choose between RunwayML and AnimateDiff
- **Intuitive Web UI**: Modern, responsive interface for video generation
- **Real-time Status Tracking**: Monitor video generation progress
- **Customizable Settings**: Control duration, resolution, and frame rate
- **RESTful API**: Full API for programmatic access
- **Error Handling**: Comprehensive error messages and validation

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- RunwayML API key (optional, for RunwayML provider)

### Installation

1. **Clone or navigate to the project:**
```bash
cd RS\ Ai
```

2. **Create a Python virtual environment:**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. **Install dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
# Copy the example file
cp ../.env.example ../.env

# Edit .env and add your API keys
# For RunwayML: Get your API key from https://runwayml.com/
```

5. **Run the application:**
```bash
python app.py
```

6. **Access the web interface:**
Open your browser and go to `http://localhost:5000`

## 📁 Project Structure

```
RS Ai/
├── backend/
│   ├── app.py                 # Flask application
│   ├── config.py              # Configuration management
│   ├── video_generator.py      # Video generation logic
│   ├── utils.py               # Utility functions
│   └── requirements.txt        # Python dependencies
├── frontend/
│   ├── index.html             # Main web interface
│   ├── css/
│   │   └── style.css          # Styling
│   └── js/
│       └── script.js          # Frontend logic
├── .env.example               # Environment template
└── README.md                  # This file
```

## 🎬 Usage

### Web Interface

1. Enter a detailed description of the video you want to generate
2. Select an AI provider (RunwayML recommended)
3. Choose video duration (1-60 seconds)
4. Click "Generate Video"
5. Monitor the generation status

### API Usage

#### Generate Video
```bash
POST /api/generate
Content-Type: application/json

{
  "prompt": "A serene ocean sunset with waves crashing on the beach",
  "provider": "runway",
  "duration": 5
}
```

Response:
```json
{
  "success": true,
  "message": "Video generation started",
  "data": {
    "job_id": "20260304_123456",
    "status": "processing",
    "provider": "RunwayML"
  }
}
```

#### Check Status
```bash
GET /api/status/{job_id}
```

#### Get Configuration
```bash
GET /api/config
```

#### Health Check
```bash
GET /api/health
```

## ⚙️ Configuration

Edit the `.env` file to customize:

- `RUNWAY_API_KEY`: Your RunwayML API key
- `MAX_VIDEO_LENGTH`: Maximum video duration (seconds)
- `VIDEO_WIDTH`: Video width in pixels
- `VIDEO_HEIGHT`: Video height in pixels
- `FPS`: Frames per second
- `OUTPUT_DIR`: Directory for generated videos
- `CORS_ORIGINS`: Allowed CORS origins
- `DEBUG`: Enable/disable debug mode

## 📚 Prompt Tips for Better Results

- **Be Specific**: "An astronaut walking on Mars with Earth visible in the sky" works better than "space scene"
- **Include Style**: "cinematic, 4K, professional lighting"
- **Describe Motion**: "slowly panning across the landscape"
- **Set Mood**: "dramatic, dark, moody" or "bright, cheerful, optimistic"
- **Add Details**: "with soft bokeh background" or "with particle effects"

## 🔌 API Providers

### RunwayML
- Professional video generation
- High-quality output
- Requires API key: https://runwayml.com/
- Supports custom duration and resolution

### AnimateDiff
- Open-source animation framework
- Local processing possible
- Good for specific animation styles
- No API key required for local setup

## 🛠️ Development

### Adding New Providers

1. Create a new method in `backend/video_generator.py`:
```python
def generate_with_new_provider(self, prompt, duration=5):
    # Implementation here
    pass
```

2. Add to the provider selection in `backend/app.py`:
```python
elif provider == 'new_provider':
    result = generator.generate_with_new_provider(prompt, duration)
```

3. Update the frontend provider selection in `frontend/index.html`

### Extending the UI

The frontend is built with vanilla HTML, CSS, and JavaScript for simplicity. To add features:

1. Add form fields in `frontend/index.html`
2. Update JavaScript handlers in `frontend/js/script.js`
3. Update backend API endpoints in `backend/app.py`

## 🐛 Troubleshooting

### "RunwayML API key not configured"
- Add your API key to the `.env` file
- Restart the Flask application

### "Cannot connect to backend"
- Ensure Flask is running: `python backend/app.py`
- Check if the port 5000 is available
- Verify CORS settings in `.env`

### Video generation timeout
- Try shorter duration first (5 seconds)
- Check API provider status
- Verify internet connection

## 📝 API Response Format

All API responses follow this format:
```json
{
  "success": true/false,
  "message": "Status message",
  "data": {},
  "timestamp": "2026-03-04T12:00:00.000000"
}
```

## 🔐 Security Notes

- Change `SECRET_KEY` in `.env` for production
- Use HTTPS in production
- Validate all user inputs on backend
- Implement rate limiting for API endpoints
- Store API keys securely

## 📄 License

This project is open source. Use it according to your needs.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Improve documentation
- Add new providers

## 📧 Support

For issues or questions, please refer to:
- RunwayML docs: https://docs.runwayml.com/
- AnimateDiff: https://github.com/guoyww/AnimateDiff

## 🎓 Resources

- [RunwayML API Documentation](https://docs.runwayml.com/)
- [AnimateDiff GitHub](https://github.com/guoyww/AnimateDiff)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Python Requests Library](https://docs.python-requests.org/)

---

**Version**: 1.0.0  
**Last Updated**: March 4, 2026
