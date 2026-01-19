#!/usr/bin/env python3
"""
Make an outbound call to test the OpenAI Realtime RAG system.
"""

import os
import sys
import urllib.parse
from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()

# Get configuration
account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_number = os.getenv("TWILIO_PHONE_NUMBER", "+13343423407")
ngrok_url = os.getenv("NGROK_URL", "https://unthinkable-uneugenical-edwin.ngrok-free.dev")
project_id = int(os.getenv("CUSTOMGPT_PROJECT_ID", "1"))
personal_phone = os.getenv("PERSONAL_PHONE_NUMBER", "+919121564760")

if not account_sid or not auth_token:
    print("Error: TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN must be set in .env")
    sys.exit(1)

# Initialize Twilio client
client = Client(account_sid, auth_token)

def make_call(to_number: str, introduction: str = "Hello! How can I assist you today?"):
    """Make an outbound call that will use OpenAI Realtime RAG."""
    
    # URL encode the parameters
    encoded_phone = urllib.parse.quote_plus(personal_phone)
    encoded_intro = urllib.parse.quote_plus(introduction)
    
    # The webhook URL for incoming calls
    webhook_url = f"{ngrok_url}/incoming-call?project_id={project_id}&phone_number={encoded_phone}&introduction={encoded_intro}"
    
    print(f"Making call to: {to_number}")
    print(f"From: {twilio_number}")
    print(f"Webhook URL: {webhook_url}")
    print(f"Project ID: {project_id}")
    print(f"\nThis will connect to OpenAI Realtime API with RAG via CustomGPT")
    print("The AI will be able to answer questions using your knowledge base.\n")
    
    try:
        call = client.calls.create(
            to=to_number,
            from_=twilio_number,
            url=webhook_url,
            method='GET'
        )
        
        print(f"\n✓ Call initiated!")
        print(f"  Call SID: {call.sid}")
        print(f"  Status: {call.status}")
        print(f"  To: {to_number}")
        print(f"  From: {twilio_number}")
        print(f"\n⚠ Make sure:")
        print(f"  1. Server is running on port 5051")
        print(f"  2. ngrok is running and exposing port 5051")
        print(f"  3. CustomGPT API key is set in .env (if using RAG)")
        
        return call
    
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Make an outbound call using OpenAI Realtime RAG"
    )
    parser.add_argument(
        "to_number",
        nargs="?",
        default=personal_phone,
        help="Phone number to call (E.164 format, default: PERSONAL_PHONE_NUMBER from .env)"
    )
    parser.add_argument(
        "--introduction",
        default="Hello! I'm calling from Apex Neural. How can I assist you today?",
        help="Introduction message for the AI"
    )
    parser.add_argument(
        "--project-id",
        type=int,
        default=project_id,
        help="CustomGPT project ID (default: from .env)"
    )
    
    args = parser.parse_args()
    
    # Update project_id if provided
    if args.project_id != project_id:
        project_id = args.project_id
    
    make_call(args.to_number, args.introduction)
