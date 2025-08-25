import os
import base64
import io
import cairosvg
from promptflow.core import tool
from openai import AzureOpenAI
from dotenv import load_dotenv
from PIL import Image
load_dotenv()


# The inputs section will change based on the arguments of the tool function, after you save the code
# Adding type to arguments and return value will help the system show the types properly
# Please update the function name/signature per need

def _convert_base64_to_png_base64(base64_str, file_type):
    """
    Convert base64-encoded SVG or BMP to PNG and return it as base64 string.

    :param base64_str: base64 string of SVG or BMP file
    :param file_type: 'svg' or 'bmp'
    :return: base64 string of PNG image
    """
    image_bytes = base64.b64decode(base64_str)
    output_buffer = io.BytesIO()

    if file_type.lower() == 'svg':
        # Convert SVG bytes to PNG bytes using cairosvg
        cairosvg.svg2png(bytestring=image_bytes, write_to=output_buffer)

    elif file_type.lower() == 'bmp':
        # Convert BMP bytes to PNG using PIL
        image = Image.open(io.BytesIO(image_bytes))
        image.save(output_buffer, format='PNG')

    else:
        raise ValueError("Unsupported file type. Use 'svg' or 'bmp'.")

    output_buffer.seek(0)
    png_base64 = base64.b64encode(output_buffer.read()).decode('utf-8')
    return png_base64




@tool
def extract_text(image_data):

    client = AzureOpenAI(
        api_version="2024-12-01-preview",
        azure_endpoint=os.getenv("AZURE_OPENAI_MODEL_SERVICE_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_MODEL_SERVICE_KEY")
    )


    if image_data['file_type'] == "image/svg+xml":
        image_data['file_data'] = _convert_base64_to_png_base64(image_data['file_data'], 'svg')
    
    if image_data['file_type'] == "image/bmp":
        image_data['file_data'] = _convert_base64_to_png_base64(image_data['file_data'], 'bmp')



    response = client.chat.completions.create(
     messages=[
        {
            "role": "user",
            "content": [
                { "type": "text", "text": "Extract all visible text from the image. If the image contains no text (don't write there is no text or such statement), provide a description of its visual content." },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_data['file_data']}",
                    },
                },
            ],
        }
    ],
    max_tokens=4096,
    temperature=0.1,
    top_p=1.0,
    model=os.getenv("AZURE_OPENAI_MODEL_DEPLOYMENT_NAME")
    )

    return response.choices[0].message.content