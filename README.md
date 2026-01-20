# OpenAI Realtime API with Twilio Voice - Apex Neural AI Assistant

This application demonstrates how to use [Twilio Voice](https://www.twilio.com/docs/voice) and [Media Streams](https://www.twilio.com/docs/voice/media-streams), and [OpenAI's Realtime API](https://platform.openai.com/docs/) to make a phone call with an AI assistant that explains Apex Neural services and offers.

The application opens websockets with the OpenAI Realtime API and Twilio, and sends voice audio from one to the other to enable a two-way conversation. It uses OpenAI's knowledge base (embedded in system instructions) to provide information about Apex Neural.

This application uses the following Twilio products in conjunction with OpenAI's Realtime API:
- Voice (and TwiML, Media Streams)
- Phone Numbers

## Features

- **Two-way voice conversation** with OpenAI Realtime API
- **Apex Neural knowledge base** - Embedded information about services, offers, and pricing
- **Immediate offer explanation** - AI starts speaking about offers when call connects
- **Natural conversation** - Full two-way dialogue with speech detection
- **Call recording** - Automatic recording of calls
- **Optional call transfer** - Press "0" to transfer to support (requires Redis)

## Prerequisites

To use the app, you will need:

- **A Twilio account.** You can sign up for a free trial [here](https://www.twilio.com/try-twilio) and [buy a number](https://help.twilio.com/articles/223135247-How-to-Search-for-and-Buy-a-Twilio-Phone-Number-from-Console) to purchase a phone number.
- **An OpenAI account and an OpenAI API Key.** You can sign up [here](https://platform.openai.com/).
- **ngrok** - For exposing your local server to the internet. Download [here](https://ngrok.com/).

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/apexneural-praveen/voiceai.git
cd voiceai
```

### 2. Set Up Environment

Create a virtual environment and install dependencies:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and update with your credentials:

```bash
cp .env.example .env
```

Edit `.env` and set the following:

```env
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890
OPENAI_API_KEY=your_openai_api_key
PORT=5051
NGROK_URL=https://your-ngrok-url.ngrok-free.dev
PERSONAL_PHONE_NUMBER=+1234567890
REDIS_URL=redis://localhost:6379  # Optional
```

### 4. Start Services

#### Option A: Manual Start (Recommended for Development)

**Terminal 1 - Start Uvicorn Server:**
```bash
cd /path/to/voiceai
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 5051
```

**Terminal 2 - Start Ngrok:**
```bash
ngrok http 5051
```

Copy the ngrok forwarding URL (e.g., `https://xxxxx.ngrok-free.dev`) and update `NGROK_URL` in your `.env` file.

#### Option B: Background Process Start

```bash
# Start Uvicorn in background
cd /path/to/voiceai
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 5051 > /tmp/realtime_poc.log 2>&1 &

# Start Ngrok in background
ngrok http 5051 > /tmp/ngrok.log 2>&1 &

# Monitor logs
tail -f /tmp/realtime_poc.log
```

### 5. Verify Services Are Running

```bash
# Check Uvicorn
ps aux | grep "uvicorn.*main:app" | grep -v grep

# Check Ngrok
ps aux | grep ngrok | grep -v grep

# Test server
curl http://localhost:5051/
# Should return: <h1>Twilio Media Stream Server is running!</h1>

# Get ngrok URL
curl -s http://localhost:4040/api/tunnels | python3 -m json.tool | grep public_url
```

### 6. Make a Call

Once both services are running:

```bash
cd /path/to/voiceai
source venv/bin/activate
python make_call.py
```

Or specify a phone number:

```bash
python make_call.py +1234567890
```

## How It Works

1. **Call Initiation**: `make_call.py` initiates a call via Twilio API
2. **Incoming Call Handler**: Twilio sends a webhook to `/incoming-call` endpoint
3. **Media Stream**: Twilio connects via WebSocket to `/media-stream` endpoint
4. **OpenAI Connection**: Server connects to OpenAI Realtime API
5. **Audio Streaming**: Audio flows bidirectionally:
   - Twilio → Server → OpenAI (user speech)
   - OpenAI → Server → Twilio (AI responses)
6. **Knowledge Base**: AI uses embedded Apex Neural knowledge in system instructions

## Project Structure

```
.
├── main.py                 # Main FastAPI application
├── make_call.py            # Script to initiate outbound calls
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create from .env.example)
├── .env.example           # Example environment variables
├── README.md              # This file
└── static/                # Static files (typing sound, etc.)
```

## Key Features Explained

### Apex Neural Knowledge Base

The AI assistant has embedded knowledge about:
- Apex Neural services (Cloud & Data Engineering, Logistics, Digital Transformation, etc.)
- Industries served (Healthcare, Logistics, Industrial Engineering, etc.)
- **Special Offers**:
  - FREE 30-Day Trial (no credit card required)
  - Starter Plan: $29/month for first 3 months (Save $60)
  - Professional Plan: 2 months FREE with annual plan
  - Enterprise Plan: Custom pricing with exclusive benefits

### Immediate Offer Explanation

When a call connects, the AI immediately explains Apex Neural offers without waiting for user input. This is handled by the `send_initial_offer_message()` function.

### Two-Way Conversation

The system uses OpenAI's Realtime API with:
- **Server VAD** (Voice Activity Detection) for turn detection
- **G.711 μ-law** audio format (compatible with Twilio)
- **Real-time audio streaming** for natural conversation

### Optional Redis Support

Redis is optional and only used for call transfer functionality:
- If user presses "0" or says "Operator"/"Live Agent"
- System stores transfer state in Redis
- On call end, checks Redis and transfers if needed
- **System works perfectly without Redis** - calls just hang up normally

## Troubleshooting

### "Application Error" Message

1. Check server logs: `tail -f /tmp/realtime_poc.log`
2. Verify ngrok is running: `ps aux | grep ngrok`
3. Verify ngrok URL matches `.env`: Check `NGROK_URL`
4. Check OpenAI API key is valid
5. Ensure port 5051 is not in use: `netstat -tlnp | grep 5051`

### Call Not Connecting

1. Verify Twilio credentials in `.env`
2. Check ngrok is forwarding to port 5051
3. Ensure server is running: `curl http://localhost:5051/`
4. Check Twilio webhook URL matches ngrok URL

### No Audio / One-Way Communication

1. Check WebSocket connection in logs
2. Verify OpenAI API connection: Look for "Connected to OpenAI Realtime API"
3. Check audio format: Should be `g711_ulaw`
4. Review session update logs

### Redis Connection Failed

This is **normal and expected** if Redis requires authentication or is not running. The system continues without Redis. Only call transfer feature will be disabled.

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TWILIO_ACCOUNT_SID` | Yes | Your Twilio Account SID |
| `TWILIO_AUTH_TOKEN` | Yes | Your Twilio Auth Token |
| `TWILIO_PHONE_NUMBER` | Yes | Your Twilio phone number (E.164 format) |
| `OPENAI_API_KEY` | Yes | Your OpenAI API key |
| `PORT` | No | Server port (default: 5051) |
| `NGROK_URL` | Yes | Your ngrok forwarding URL |
| `PERSONAL_PHONE_NUMBER` | Yes | Phone number to call (E.164 format) |
| `REDIS_URL` | No | Redis connection URL (optional) |

## Stopping Services

```bash
# Stop Uvicorn
pkill -f "uvicorn.*main:app"

# Stop Ngrok
pkill -f ngrok

# Stop all
pkill -f "uvicorn.*main:app"; pkill -f ngrok
```

## Monitoring

### View Server Logs
```bash
tail -f /tmp/realtime_poc.log
```

### View Ngrok Logs
```bash
tail -f /tmp/ngrok.log
```

### Check Service Status
```bash
# All services
ps aux | grep -E "(uvicorn|ngrok)" | grep -v grep

# Port status
netstat -tlnp | grep -E "(5051|4040)"
```

## Development

### Running in Development Mode

```bash
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 5051 --reload
```

### Testing Endpoints

```bash
# Test root endpoint
curl http://localhost:5051/

# Test incoming call endpoint
curl "http://localhost:5051/incoming-call?project_id=1&phone_number=%2B1234567890&introduction=test"
```

## License

This project is licensed under the MIT License.

## Support

For issues or questions, please open an issue on GitHub.

## Acknowledgments

- Built with [Twilio Voice](https://www.twilio.com/docs/voice)
- Powered by [OpenAI Realtime API](https://platform.openai.com/docs/)
- For [Apex Neural](https://apexneural.com/) - AI Transformation Studio
