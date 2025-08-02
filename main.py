
import requests
import json
from openai import OpenAI
from fastapi import FastAPI
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()


@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/bills")
def get_bills():
    head = "https://api.congress.gov/"
    endpoint = "v3/bill"
    apikey = os.getenv("CONGRESSAPIKEY")

    params = {
        "format": "json",
        "api_key": apikey
    }
    # Perform the GET request to the general bill endpoint
    response = requests.get(head + endpoint, params=params)
    bills = response.json()['bills']
    return bills

@app.get("/pdf")
def get_pdf(bill_congress,bill_type,bill_number):
    head = "https://api.congress.gov/"
    apikey = os.getenv("CONGRESSAPIKEY")
    params = {
        "format": "json",
        "api_key": apikey
    }
    
    textpoint = f"v3/bill/{bill_congress}/{bill_type}/{bill_number}/text"
    reponse = requests.get(head + textpoint, params=params)
    while len(reponse.json()['textVersions']) == 0:
        bill_congress -= 1
        textpoint = f"v3/bill/{bill_congress}/{bill_type}/{bill_number}/text"
        reponse = requests.get(head + textpoint, params=params)
    pdf = reponse.json()['textVersions'][0]['formats'][1]['url']
    return pdf

@app.get("/response")
def get_response(url, input):
    api_key = os.getenv("OPENAPIKEY")
    client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model="gpt-4.1",
        input=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_file",
                        "file_url": url,
                    },
                    {
                        "type": "input_text",
                        "text": input,
                    },
                ],
            },
        ]
    )

    print(response.output_text)


# print(len(bills))
# numbrdex = int(input("What bill would you like? "))
# while numbrdex > 20 or numbrdex < 0:
#   numbrdex = int(input("What bill would you like? "))

# bill = bills[numbrdex - 1]
# bill_number = bill['number']
# bill_type = bill["type"].lower()
# bill_congress = bill['congress']
# billsthatwork = []

# Perform the GET request to the specfic bill to get its text

