import base64
import io
import os
import mammoth
from promptflow import tool
from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.core.credentials import AzureKeyCredential
from azure.ai.vision.imageanalysis.models import VisualFeatures
from dotenv import load_dotenv
load_dotenv()

def _azure_ocr_image(image_bytes):

    client = ImageAnalysisClient(
        endpoint=os.getenv("AZURE_VISION_SERVICE_ENDPOINT"),
        credential=AzureKeyCredential(os.getenv("AZURE_VISION_SERVICE_KEY"))
    )

    result = client.analyze(
        image_data=io.BytesIO(image_bytes),
        visual_features=[VisualFeatures.READ]
    )
    
    if result.read and result.read.blocks:
        text = "\n".join([line.text for block in result.read.blocks for line in block.lines])
        return text
    return "No text found"

def _convert_image(image):
    with image.open() as img_file:
        image_bytes = img_file.read()
    try:
        ocr_text = _azure_ocr_image(image_bytes)
    except Exception as e:
        print(e)
        ocr_text = ""
    return {
        "src": "data:image/png;base64",
        "alt": ocr_text
    }


@tool
def my_python_tool(input) -> str:

    file_bytes = base64.b64decode(input['file_data'])
    docx_stream = io.BytesIO(file_bytes)
    result = mammoth.convert_to_markdown(docx_stream, convert_image=mammoth.images.img_element(_convert_image))
    mark_down = result.value
    return mark_down


