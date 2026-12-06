from flask import Flask,jsonify

#create a flask application

app = Flask(__name__)

#home page
@app.route('/')
def home():
    return "Welcome to the AI-Travel-Planner"
#health check api

@app.route('/api/health')
def health():
    return jsonify({
        "status": "Success",
        "message": "AI-Travel-Planner API is running"

    })

#start server
if __name__ == "__main__":
    app.run(debug=True)
