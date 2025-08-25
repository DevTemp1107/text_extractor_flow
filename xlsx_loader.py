import base64
import pandas as pd
from io import BytesIO
from promptflow import tool


# The inputs section will change based on the arguments of the tool function, after you save the code
# Adding type to arguments and return value will help the system show the types properly
# Please update the function name/signature per need
@tool
def extract_text(input):
    decoded_bytes = base64.b64decode(input["file_data"])
    excel_buffer = BytesIO(decoded_bytes)
    df = pd.read_excel(excel_buffer)
    df_text = df.to_string(index=False)
    return df_text
