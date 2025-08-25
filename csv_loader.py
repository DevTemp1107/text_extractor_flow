import base64
import pandas as pd
from promptflow.core import tool
from io import StringIO


# The inputs section will change based on the arguments of the tool function, after you save the code
# Adding type to arguments and return value will help the system show the types properly
# Please update the function name/signature per need


@tool
def extract_text(input):

    file_data_base64 = input["file_data"] 
    decoded_bytes = base64.b64decode(file_data_base64)
    csv_text = decoded_bytes.decode("utf-8")
    csv_buffer = StringIO(csv_text)
    df = pd.read_csv(csv_buffer)
    df = df.to_string(index=False)
    return df
