from flask import Flask,jsonify,request,render_template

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

    #if all validation pass,return the recieved travel details
    return jsonify({
        "status":"Success",
        "message": "travel details recieved successfully",

        #store the user's travel details in the response
        "trip":{
            "destination" : data.get("destination"),#get is method,we use parantheses
            "start_date" : data.get("start_date"),
            "end_date" : data.get("end_date"),
            "budget" : budget

        }

    }),201 #resource created
        
        





#start server
if __name__ == "__main__":
    app.run(debug=True,use_reloader=False)
