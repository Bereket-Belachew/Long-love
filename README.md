# Long Love - Interactive Long Distance Relationship App

A comprehensive FastAPI application designed to help couples maintain strong connections across distances through real-time messaging, advanced AI-powered features, relationship management, and a beautiful web interface.

## ✨ Advanced AI-Powered Features

- **🤖 Sophisticated AI Message Generation**: Context-aware message generation with multiple scenarios
- **📅 Calendar-Integrated AI**: AI responses based on calendar events and availability
- **🎯 Scenario-Based Responses**: Unavailable, busy, romantic, supportive, and playful message types
- **🧠 Advanced Prompt Engineering**: Sophisticated prompt templates for different relationship contexts
- **🔍 AI Testing & Evaluation**: Comprehensive testing framework for AI message quality
- **⚡ Real-time AI Responses**: Instant AI-generated responses based on user status
- **🎨 Personalized AI**: Context-aware personalization based on relationship history and mood

## Core Features

- **Real-time Communication**: WebSocket-based instant messaging between partners
- **Advanced AI Messaging**: Intelligent conversation suggestions with sophisticated prompt templates
- **User Authentication**: Secure JWT-based authentication system
- **Relationship Management**: Partner invitation and connection system
- **Calendar Integration**: Synchronized schedules with AI context awareness
- **Web Interface**: Modern, responsive frontend with real-time updates
- **Mobile Responsive**: Works seamlessly on desktop and mobile devices

## Project Structure

```
Long Love/
├── app/                    # Main application code
│   ├── __init__.py        # Package initialization
│   ├── main.py           # FastAPI application entry point
│   ├── config.py         # Configuration management
│   ├── config/           # AI configuration
│   │   ├── __init__.py   # Config package init
│   │   └── ai_config.py  # AI service configuration
│   ├── models/           # Data models and schemas
│   │   ├── user.py       # User authentication models
│   │   ├── relationship.py # Relationship management models
│   │   ├── message.py    # Message models
│   │   └── ai_message.py # AI message models
│   ├── services/         # Business logic and external APIs
│   │   ├── auth_service.py # Authentication service
│   │   ├── relationship_service.py # Relationship management
│   │   ├── message_service.py # Message handling
│   │   ├── openai_service.py # Enhanced OpenAI service
│   │   ├── free_ai_service.py # Free AI service
│   │   ├── calendar_service.py # Calendar integration
│   │   ├── prompt_template_manager.py # AI prompt management
│   │   ├── ai_context_service.py # AI context gathering
│   │   └── ai_testing_service.py # AI testing and evaluation
│   ├── routes/           # API route handlers
│   │   ├── auth.py       # Authentication endpoints
│   │   ├── relationships.py # Relationship management
│   │   ├── messages.py   # Messaging endpoints
│   │   ├── ai.py         # Advanced AI endpoints
│   │   ├── websocket.py  # WebSocket connections
│   │   └── static.py     # Frontend serving
│   └── utils/            # Utility modules
│       ├── websocket_manager.py # WebSocket connection management
│       └── ai_message_utils.py # AI message utilities
├── tests/               # Test files
│   ├── __init__.py      # Test package init
│   └── test_ai_message_generation.py # AI functionality tests
├── frontend/             # Web interface
│   ├── index.html        # Main HTML file
│   ├── styles.css        # CSS styling
│   └── app.js           # JavaScript application logic
├── requirements.txt      # Production dependencies
├── requirements-dev.txt  # Development dependencies
├── .env.example         # Environment variables template
├── run.py              # Development server runner
├── setup.sh           # Project setup script
└── README.md          # This file
```

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Setup

1. **Clone the repository** (if applicable) or navigate to the project directory
2. **Run the setup script**:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```
   
   This will:
   - Create a virtual environment
   - Install all dependencies
   - Copy `.env.example` to `.env`
   - Provide setup instructions

3. **Configure environment variables**:
   - Edit the `.env` file with your API keys and secrets
   - See `.env.example` for required variables
   - **Important**: Generate strong secret keys for JWT_SECRET_KEY and SECRET_KEY

4. **Start the development server**:
   ```bash
   python run.py
   ```
   
   Or manually:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **Access the application**:
   - **Web Interface**: http://localhost:8000/app
   - **API**: http://localhost:8000
   - **Interactive API docs**: http://localhost:8000/docs
   - **Health check**: http://localhost:8000/health

## How to Use

### 1. User Registration & Authentication

1. Open http://localhost:8000/app in your browser
2. Click "Register" to create a new account
3. Fill in your details (name, email, password)
4. Login with your credentials

### 2. Connect with Your Partner

1. After logging in, you'll see the relationship status
2. Click "Send Invitation" and enter your partner's email
3. Your partner needs to register and accept the invitation
4. Once accepted, you'll both be connected!

### 3. Real-time Messaging

1. Once connected, the chat interface will appear
2. Type messages and send them instantly
3. See when your partner is typing
4. Messages are delivered in real-time via WebSocket

### 4. Advanced AI-Powered Features

#### AI Message Generation
- **Context-Aware Messages**: AI generates messages based on calendar events, mood, and relationship context
- **Scenario-Based Responses**: Choose from unavailable, busy, romantic, supportive, or playful scenarios
- **Calendar Integration**: AI considers your schedule to generate appropriate responses
- **Personalized Content**: Messages are tailored based on relationship history and preferences

#### Available AI Scenarios
- **Unavailable**: Automated responses when you're in meetings, sleeping, or busy
- **Busy**: Contextual messages during work, study, or travel periods
- **General Update**: Daily check-ins and status updates with calendar context
- **Romantic**: Anniversary messages, date planning, and expressions of love
- **Supportive**: Encouraging messages during difficult times or stress
- **Playful**: Fun messages, jokes, and game suggestions

#### AI Testing & Evaluation
- **Quality Assessment**: AI evaluates message appropriateness and tone consistency
- **Multiple Variations**: Generate multiple options for the same scenario
- **Performance Metrics**: Track response times and quality scores
- **A/B Testing**: Compare different prompt variations and models

## Manual Setup

If you prefer manual setup:

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # For development
   ```

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and secrets
   ```

## Environment Variables

Required environment variables (see `.env.example`):

### Authentication & Security
- `JWT_SECRET_KEY`: Secret key for JWT token signing (minimum 32 characters)
- `SECRET_KEY`: Secret key for FastAPI sessions (minimum 32 characters)
- `BCRYPT_ROUNDS`: Number of rounds for password hashing (default: 12)

### JWT Configuration
- `JWT_ALGORITHM`: JWT signing algorithm (default: HS256)
- `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time (default: 1440 = 24 hours)

### API Keys
- `OPENAI_API_KEY`: Your OpenAI API key for AI features
- `GOOGLE_CALENDAR_CREDENTIALS_PATH`: Path to Google Calendar credentials JSON (optional)

### AI Configuration
- `AI_MODEL_PREFERENCE`: Preferred AI model (gpt-3.5-turbo or gpt-4)
- `AI_TEMPERATURE_DEFAULT`: Default temperature for AI generation (0.0 to 2.0)
- `AI_MAX_TOKENS_DEFAULT`: Default max tokens for AI generation
- `AI_RATE_LIMIT_PER_MINUTE`: AI API rate limit per minute
- `AI_CACHE_ENABLED`: Enable AI response caching

### Application Settings
- `DEBUG`: Enable debug mode (true/false)
- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)
- `ALLOWED_ORIGINS`: CORS origins (comma-separated)

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user profile
- `GET /auth/verify-token` - Verify JWT token

### Relationships
- `POST /relationships/invite` - Send relationship invitation
- `GET /relationships/me` - Get current relationship status
- `POST /relationships/accept/{invite_id}` - Accept invitation
- `GET /relationships/partner` - Get partner profile
- `GET /relationships/invites` - Get pending invitations

### Messaging
- `POST /messages` - Send message
- `GET /messages/conversation` - Get conversation messages
- `POST /messages/ai/generate` - Generate AI message
- `POST /messages/ai/status-update` - Generate status update

### Advanced AI Features
- `POST /ai/generate-message` - Generate context-aware AI messages
- `POST /ai/generate-unavailable-response` - Generate automated unavailable responses
- `POST /ai/generate-busy-response` - Generate busy period responses
- `POST /ai/generate-status-update` - Generate status updates with calendar integration
- `GET /ai/scenarios` - Get available AI scenarios and descriptions
- `POST /ai/test-generation` - Test AI generation with multiple variations
- `GET /ai/prompt-templates` - View available prompt templates
- `GET /ai/usage-stats` - Get AI usage statistics
- `POST /ai/validate-message` - Validate AI-generated message quality
- `GET /ai/health` - AI services health check

### WebSocket
- `WS /ws/{user_id}` - Real-time messaging connection

## WebSocket Events

The WebSocket connection supports these message types:

- `new_message` - New message received
- `ai_message` - AI-generated message
- `typing` - Typing indicator
- `partner_online` - Partner came online
- `partner_offline` - Partner went offline
- `relationship_invite` - New relationship invitation
- `relationship_accepted` - Relationship invitation accepted

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black app/
isort app/
```

### Linting

```bash
flake8 app/
mypy app/
```

### Pre-commit Hooks

```bash
pre-commit install
pre-commit run --all-files
```

## Troubleshooting

### Common Issues

1. **WebSocket Connection Failed**
   - Check if the server is running
   - Verify JWT token is valid
   - Check browser console for errors

2. **Authentication Errors**
   - Ensure JWT_SECRET_KEY is set in .env
   - Check token expiration time
   - Verify user is registered

3. **Relationship Invitation Issues**
   - Partner must be registered first
   - Check email addresses match exactly
   - Verify invitation hasn't expired

4. **AI Features Not Working**
   - Ensure OPENAI_API_KEY is set
   - Check API key has sufficient credits
   - Verify network connectivity
   - Check AI_MODEL_PREFERENCE is valid (gpt-3.5-turbo or gpt-4)
   - Verify AI rate limits are not exceeded

5. **AI Message Quality Issues**
   - Check AI_TEMPERATURE_DEFAULT setting (0.0-2.0)
   - Verify context is being provided correctly
   - Test different scenarios using /ai/test-generation endpoint
   - Check prompt templates using /ai/prompt-templates endpoint

6. **Calendar Integration Issues**
   - Ensure GOOGLE_CALENDAR_CREDENTIALS_PATH is correct
   - Verify calendar service is properly initialized
   - Check calendar events are being fetched correctly
   - Test calendar context in AI generation

### Debug Mode

Enable debug mode in `.env`:
```
DEBUG=true
```

This will provide more detailed error messages and logging.

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Web Interface**: http://localhost:8000/app

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue in the repository or contact the development team.
