
import os
from dotenv import load_dotenv
from google import genai

# Load .env file to access environment variables
load_dotenv()

# Check whether the Gemini API key exists
#os.getenv: retrieves the API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

# Create Gemini client
client = genai.Client(api_key=api_key)

# Send our first prompt to Gemini
try:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Create a simple 3-day travel itinerary for Jaipur. Include places to visit and activities for each day."
    )

    # Display the AI-generated response
    print("\nAI GENERATED TRAVEL ITINERARY:\n")
    #Retrieves the generated text
    print(response.text)

except Exception as error:
    print("API request failed:", error)

#closes the client connection to the Gemini API
finally:
    client.close()
