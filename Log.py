import numpy as np
import matplotlib.pyplot as plt
import subprocess
import os
import flask
import re
import csv

app = flask.Flask(__name__)
with open("Log.html", "r") as f:
    HTML_TEMPLATE = f.read()

@app.route('/')
def index():
    # Render HTML directly as a string
    return flask.render_template_string(HTML_TEMPLATE)

@app.route('/upload',methods=['POST'])
def upload_file():
    if 'Log-File' not in flask.request.files:
        return flask.redirect(flask.request.url)
    
    file = flask.request.files['Log-File']

    if file.filename == '':
        return flask.redirect(flask.request.url)
    if file and file.filename.endswith('.log'):
        filename = file.filename

        current_dir = os.path.dirname(os.path.abspath(__file__))

        file.save(os.path.join(current_dir, filename))

        type=flask.request.form.get("type")

        m1=flask.request.form.get("month1")
        d1=flask.request.form.get("date1")
        t1=flask.request.form.get("time1")

        m2=flask.request.form.get("month2")
        d2=flask.request.form.get("date2")
        t2=flask.request.form.get("time2")

        from_date = m1 + " " + d1 + " " + t1
        to_date = m2 + " " + d2 + " " + t2

        html="""
<!DOCTYPE html>
<html>
<head>
    <title>Structured CSV Table</title>
    <style>
    body,h1 {
        padding: 10px;
    }
    table {
        border-collapse: collapse;
        width: 100%;
    }
    th, td {
        border: 1px solid #ddd;
        padding: 8px;
        text-align: left;
        font-size: 1.06em;
    }
    th {
        background-color: #f2f2f2;
        font-size: 1.08;
    }
    tr:nth-child(even) {
        background-color: #f9f9f9;
    }
    button {
        background-color: #007BFF;
        border-radius: 4px;
        padding: 6px;
        color: yellow;
        cursor: pointer;
        font-size: 1em;
        border: none;
        position: absolute;
        right: 20px;
    }
    button:hover {
        background-color: darkblue;
        transform: scale(1.05);
    }
</style>
</head>
<body>
    <h1>Structured CSV:</h1>

    <a href="temp.csv" download>
        <button>Download File</button>
    </a>
    <br><br><br>
"""

        html_plot = """
<!DOCTYPE html>
<html>
<head>
    <title>Pie,Bar,Line graph</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: lightgray;
            text-align: center;
            padding: 30px;
        }

        h1 {
            margin-bottom: 30px;
            text-align: center;
            padding: 2px;
        }

        a {
            display: inline-block;
            margin: 10px 0;
        }

        img {
            display: block;
            margin: 20px auto;
            border-radius: 10px;
            max-width: 650px;
            width: 100%;
            box-shadow: 0 4px 8px;
        }

        button {
            background-color: #007BFF;
            border-radius: 5px;
            padding: 10px 20px;
            color: yellow;
            cursor: pointer;
            font-size: 1em;
            border: none;
        }
        button:hover {
            background-color: green;
            transform: scale(1.05);
        }
    </style>
</head>
<body>
    <h1>Graphs</h1>
    <h2>Line-Graph:</h2>
    <a href="Line.jpg" download>
        <button>Download Line-graph</button>
    </a>
    <img src="Line.jpg">
    <br><br>
    <h2>Pie-Graph:</h2>
    <a href="Pie.jpg" download>
        <button>Download Pie-graph</button>
    </a>
    <img src="Pie.jpg">
    <br><br>
    <h2>Bar-Graph:</h2>
    <a href="Bar.jpg" download>
        <button>Download Bar-graph</button>
    </a>
    <img src="Bar.jpg">
</body>
</html>
"""


        if type=="Apache":

            c1=flask.request.form.get("custom1")
            c2=flask.request.form.get("custom2")
            from_date += " " + c1
            to_date += " " + c2

            t=subprocess.run(["./Apache.sh",filename,from_date,to_date], text=True , capture_output=True)
            if t.stdout.strip()=="It is not a valid file":
                return flask.render_template_string(HTML_TEMPLATE, message="The file " + filename + " is not a valid file")
            else:
                with open('table.html', 'w') as file:
                    file.write(html)
                subprocess.run(["python3","Apache.py"])
                with open('plot.html','w') as file:
                    file.write(html_plot)

        elif type=="Android":

            c1=flask.request.form.get("custom1")
            c2=flask.request.form.get("custom2")
            from_date += " " + c1
            to_date += " " + c2

            t=subprocess.run(["./Android.sh",filename,from_date,to_date], text=True , capture_output=True)
            if t.stdout.strip()=="It is not a valid file":
                return flask.render_template_string(HTML_TEMPLATE, message="The file " + filename + " is not a valid file")
            else:
                with open('table.html', 'w') as file:
                    file.write(html)
                subprocess.run(["python3","Android.py"])
                with open('plot.html','w') as file:
                    file.write(html_plot)

        elif type=="Syslog":
            
            t=subprocess.run(["./Linux.sh",filename,from_date,to_date], text=True , capture_output=True)
            if t.stdout.strip()=="It is not a valid file":
                return flask.render_template_string(HTML_TEMPLATE, message="The file " + filename + " is not a valid file")
            else:

                with open('table.html', 'w') as file:
                    file.write(html)
                subprocess.run(["python3","Linux.py"])
                with open('plot.html','w') as file:
                    file.write(html_plot)
                
        return flask.render_template_string(HTML_TEMPLATE, message="The file " + filename + " uploaded successfully!!")
    return flask.render_template_string(HTML_TEMPLATE, message="It is not a Log-File")
if __name__ == '__main__':
    app.run(debug=True)


