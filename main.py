from flask import Flask, render_template, request 
import google.generativeai as genai

import os
import PyPDF2  # help to extract text from pdf
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# Flask app Initialize
app = Flask(__name__)


# Setup the google API KEY (now from .env)
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Initialize the gemini model
model = genai.GenerativeModel("gemini-1.5-flash")

#functions for check file is scam
def predict_fake_or_real_email_content(text):
    prompt=f"""
    You are an export in identifying scam message in text,email etc.Analyze the given text and classify it as:

    -**Real/(This is real document file)** (Authentic ,safe message)
    -**Scam/Fake** (Phishing, fraud,or suspicious message)

    **for the following Text:**
    {text}

    
    **Return a clear messagae indicating whether this content is real or a scam.
    if it is a scam ,mention why it seems fraudulent. if it is real,state that it is legitimate.**

    **Only return  the classification message and nothing else.**
    Note:Don't return empty or null,you only need to return message for the input text
   """
    
    response = model.generate_content(prompt)
    return response.text.strip() if response else "Classification failed."


#function for url detection

def url_detection(url):
    prompt =f"""
    You are an advance AI model specializing in URL security classification .Analyze the give URL and classify it as one of the following categories:
    1. Real**: Safe, trusted, and non-malicious websites such as google.com, wikipedia.org, amazon.com.
    2. Phishing**: Fraudulent websites designed to steal personal information. Indicators include misspelled domains (e.g., paypa1.com instead of paypal.com), unusual subdomains, and misleading content.
    3. Malware**: URLs that distribute viruses, ransomware, or malicious software. Often includes automatic downloads or redirects to infected pages.
    4. Defacement**: Hacked or defaced websites that display unauthorized content, usually altered by attackers.

    **Example URLs and Classifications:**
    - **Real**: "https://www.microsoft.com/"
    - **Phishing**: "http://secure-login.paypa1.com/"
    - **Malware**: "http://free-download-software.xyz/"
    - **Defacement**: "http://hacked-website.com/"

    **Input URL:** {url}

    **Output Format:**  
    - Return only a string class name
    - Example output for a phishing site:  

    Analyze the URL and return the correct classification (Only name in lowercase such as benign etc.
    Note: Don't return empty or null, at any cost return the corrected class
    """
    response = model.generate_content(prompt)
    return response.text if response else "Detection failed."

#routes
@app.route("/")
def index():
    return render_template("index.html")

#ye pura api end point h
@app.route("/scam/", methods=['GET', 'POST'])
def detect_scam():
    if "file" not in request.files:
        return render_template("index.html", message="No file uploaded")
    
    file = request.files['file']
    extracted_text = ""

    if file.filename.endswith(".pdf"):
        pdf_reader = PyPDF2.PdfReader(file)
        extracted_text = " ".join(
        [page.extract_text() for page in pdf_reader.pages if page.extract_text()]
        )
    elif file.filename.endswith('.txt'):
        extracted_text = file.read().decode('utf-8') #utf-8 string main convert krta h it means jo text extract hoga wah string min convert krega
    else:
        return render_template('index.html', message="File type not supported")
    
    
    message= predict_fake_or_real_email_content((extracted_text))

    return render_template('index.html',message=message)

#url predict
@app.route("/predict" ,methods=["POST"])
def url_predict():
    url=request.form.get("url","").strip()

    if not url.startswith(('http://',"https://")):
        return render_template("index.html" ,message="Invalid URL formate...",input_url=url)
        
    classification = url_detection(url)
    return render_template('index.html',input_url=url, predicted_class = classification)

#text check
@app.route("/text-detect", methods=["POST"])
def text_detect():
    message_text = request.form.get("message", "").strip()
    if not message_text:
        return render_template("index.html", text_message="No message provided")
    
    result = predict_fake_or_real_email_content(message_text)
    return render_template("index.html", text_message=result)

# Run app
if __name__ == "__main__":
    app.run(host="0.0.0.0",debug=True)
