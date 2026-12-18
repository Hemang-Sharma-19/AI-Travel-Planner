import os
import json #it is for converting gemini response to json format

from flask import Flask, jsonify, request, render_template
from dotenv import load_dotenv
from google import genai
from datetime import date

# Load environment variables from .env
load_dotenv()

# Retrieve Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

# Check API key
if not api_key:
    raise ValueError("Gemini API key not found!")

# Create Gemini client
client = genai.Client(api_key=api_key)

# Select the model that worked in our test
MODEL = "gemini-3.5-flash-lite"


# Define the structure of our AI-generated travel itinerary
# We have created the json scheama,blueprint for Ai responses
ITINERARY_SCHEMA = {
    "type": "object",

    "properties": {

        "overview": {
            "type": "string",
            "description": "A short overview of the complete trip."
        },

        "days": {
            "type": "array",
            "items": {
                "type": "object",

                "properties": {

                    "day_number": {
                        "type": "integer"
                    },

                    "title": {
                        "type": "string"
                    },

                    "date": {
                        "type": "string"
                    },

                    "morning": {
                        "type": "array",
                        "items": {"type": "string"}
                    },

                    "afternoon": {
                        "type": "array",
                        "items": {"type": "string"}
                    },

                    "evening": {
                        "type": "array",
                        "items": {"type": "string"}
                    },

                    "estimated_cost_inr": {
                        "type": "number"
                    }
                },

                "required": [
                    "day_number",
                    "title",
                    "date",
                    "morning",
                    "afternoon",
                    "evening",
                    "estimated_cost_inr"
                ]
            }
        },

        "budget_breakdown": {
            "type": "object",

            "properties": {
                "accommodation_inr": {"type": "number"},
                "food_inr": {"type": "number"},
                "transport_inr": {"type": "number"},
                "activities_inr": {"type": "number"},
                "miscellaneous_inr": {"type": "number"},
                "total_estimated_inr": {"type": "number"}
            },

            "required": [
                "accommodation_inr",
                "food_inr",
                "transport_inr",
                "activities_inr",
                "miscellaneous_inr",
                "total_estimated_inr"
            ]
        },

        "notes": {
            "type": "array",
            "items": {"type": "string"}
        }
    },

    "required": [
        "overview",
        "days",
        "budget_breakdown",
        "notes"
    ]
}


#create a flask application

app = Flask(__name__)

#home page
@app.route('/')
def home():
    return render_template('index.html') #changed after adding the index.html file in the templates folder
#health check api

@app.route('/api/health')
def health():
    return jsonify({
        "status": "Success",
        "message": "AI-Travel-Planner API is running"

    })

#create travel plan api
#post is used to send the data to the server and create a new resource
@app.route('/api/plan',methods=['POST'])
def create_plan():
    #read the json data send by the fronted
    # silent = true prevents flask from throwing an error for invalid json data
    data = request.get_json(silent = True )

    #check that recieved data is a valid json obj or not
    if not isinstance(data,dict): #checks if the data is not a dicitonary
        return jsonify({
            "status" : "Error",
            "message" : "Invalid Json data"

        }),400 #this is http status code for bad request

    required_fields = [
        "destination",
        "start_date",
        "end_date",
        "budget"
    ]
    #now check which fields are missing or empty

    missing_fields = [field for field in required_fields 
                      if data.get(field) in (None,"")]
    
    #if any required fields are missing or empty, return an error response
    if missing_fields:
        return jsonify({
            "status":"Error",
            "missing_fields": missing_fields,

        }),400 #http status code for bad request
    # Validate travel dates
    try:

        # Convert date strings into Python date objects
        start_date = date.fromisoformat(data.get("start_date"))
        end_date = date.fromisoformat(data.get("end_date"))

        # Check whether the start date is in the past
        if start_date < date.today():
            return jsonify({
                "status": "Error",
                "message": "Start date cannot be in the past."
            }), 400

        # Check whether the end date is before the start date
        if end_date < start_date:
            return jsonify({
                "status": "Error",
                "message": "End date cannot be before start date."
            }), 400

    except (ValueError, TypeError):
        return jsonify({
            "status": "Error",
            "message": "Invalid date format. Please select valid dates."
        }), 400

    try:
        budget = float(data.get("budget"))#conver budget to numebrs

        #budget must be positive
        if budget<=0:
          raise ValueError
    except (ValueError,TypeError):
        return jsonify({
            "status":"Error",
            "message":"Budget must be a positive number"
        }),400

    
    # Create a prompt using the user's travel details
    prompt = f"""
    You are an experienced travel planner.

    Create a personalised travel itinerary using these details:

    Destination: {data.get("destination")}
    Start Date: {data.get("start_date")}
    End Date: {data.get("end_date")}
    Total Budget: INR {budget}

    Instructions:
    1. Create a day-wise travel itinerary.
    2. Suggest popular places to visit.
    3. Include morning, afternoon and evening activities.
    4. Suggest local food and experiences.
    5. Provide an estimated budget breakdown.
    6. Try to keep the complete trip within the user's budget.
    7. Make the itinerary practical and easy to follow.
    8. Do not claim that prices, opening hours or availability
       are verified in real time. Clearly label estimates.

    Present the result with clear headings for each day.
    """

    try:

        # Send the prompt to Gemini
        #and request structured json output
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            #tells gemini to generate a structured json output
            config={
                "response_mime_type": "application/json",
                "response_json_schema": ITINERARY_SCHEMA
            }
        )
            # Track Gemini token usage
            #we will keep a track of how many tokens were used in the request and response
        usage = response.usage_metadata

        if usage:
            print("Input tokens:", usage.prompt_token_count)
            print("Output tokens:", usage.candidates_token_count)
            print("Total tokens:", usage.total_token_count)
        else:
            print("Token usage information not available.")

            # Check whether Gemini returned a response
        if not response.text:
            return jsonify({
                "status": "Error",
                "message": "Gemini returned an empty response."
                }), 502

            # Convert Gemini's JSON response into a Python dictionary
        try:

            itinerary = json.loads(response.text)

        except json.JSONDecodeError:
            return jsonify({
                "status": "Error",
                "message": "Gemini returned invalid JSON."
            }), 502

        # Return the generated itinerary to the frontend
        return jsonify({
            "status": "Success",
            "message": "AI travel itinerary generated successfully",

            "trip": {
                "destination": data.get("destination"),
                "start_date": data.get("start_date"),
                "end_date": data.get("end_date"),
                "budget": budget
            },

            "itinerary": itinerary

        }), 200

    except Exception as error:

        # Display the error in the Flask terminal
        print("Gemini API error:", error)

        return jsonify({
            "status": "Error",
            "message": "Unable to generate the travel itinerary."
        }), 502

        





#start server
if __name__ == "__main__":
    app.run(debug=True,use_reloader=False)
