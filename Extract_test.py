import os
from dotenv import load_dotenv
from azure.cognitiveservices.vision.computervision import ComputerVisionClient
from azure.cognitiveservices.vision.computervision.models import OperationStatusCodes
from msrest.authentication import CognitiveServicesCredentials
from PIL import Image
import time

load_dotenv()

endpoint = os.getenv("AZURE_CV_ENDPOINT")
key = os.getenv("AZURE_CV_KEY")

client = ComputerVisionClient(endpoint, CognitiveServicesCredentials(key))

def extract_text_from_image(image_path):
    with open(image_path, "rb") as image_stream:
        read_response = client.read_in_stream(image_stream, raw=True)

    operation_location = read_response.headers["Operation-Location"]
    operation_id = operation_location.split("/")[-1]

    while True:
        result = client.get_read_result(operation_id)
        if result.status not in ['notStarted', 'running']:
            break
        time.sleep(1)

    text = ""
    if result.status == OperationStatusCodes.succeeded:
        for page in result.analyze_result.read_results:
            for line in page.lines:
                text += line.text + "\n"
    return text

if __name__ == "__main__":
    image_path = "/Users/bhargavdesai/Downloads/instagram-audience-insights-800.jpeg"
    output_text = extract_text_from_image(image_path)
    print("[EXTRACTED TEXT]")
    print(output_text)
