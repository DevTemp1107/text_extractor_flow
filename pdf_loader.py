
import pymupdf
import io
import os
import base64
from promptflow.core import tool
from dotenv import load_dotenv
from azure.ai.vision.imageanalysis import ImageAnalysisClient
from azure.core.credentials import AzureKeyCredential
from azure.ai.vision.imageanalysis.models import VisualFeatures
load_dotenv()


client = ImageAnalysisClient(
        endpoint=os.getenv("AZURE_VISION_SERVICE_ENDPOINT"),
        credential=AzureKeyCredential(os.getenv("AZURE_VISION_SERVICE_KEY"))
    )

# The inputs section will change based on the arguments of the tool function, after you save the code
# Adding type to arguments and return value will help the system show the types properly
# Please update the function name/signature per need

def _azure_ocr_image(image_bytes):

    result = client.analyze(
        image_data=io.BytesIO(image_bytes),
        visual_features=[VisualFeatures.READ]
    )
    return result


@tool
def extract_text(input) -> str:

    file_bytes = base64.b64decode(input['file_data'])
    doc = pymupdf.open(stream=io.BytesIO(file_bytes), filetype="pdf")

    text = ""
    page_num = 0
    
    for page in doc:
        text += page.get_text()
        image_list = page.get_images(full=True)
        image_ocr_text_list = []
        # print(f"processing {len(image_list)} images on the page {page_num}")

        # if len(image_list) > 1:
        for img in image_list:
            if img[5] == "DeviceGray" or img[8] == "JBIG2Decode":
                continue
            xref = img[0]
            base_image = doc.extract_image(xref)
            try:
                result = _azure_ocr_image(base_image["image"])
            except Exception as e:
                print(e)
                continue
            image_ocr_text = ""
            if result.read and len(result['readResult']['blocks']) > 0:
                for line in result['readResult']['blocks'][0]['lines']:
                    image_ocr_text += line["text"] + " "
            image_ocr_text_list.append(image_ocr_text)
        if len(image_ocr_text_list) > 0:
            text += "{'Image OCR Text'}:" "|" + " ".join(image_ocr_text_list) + "|" + "\n"
        page_num += 1

    return text

 