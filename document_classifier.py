
from promptflow.core import tool


# The inputs section will change based on the arguments of the tool function, after you save the code
# Adding type to arguments and return value will help the system show the types properly
# Please update the function name/signature per need
@tool
def my_python_tool(input: str) -> str:

    document_mapper = {

        "application/pdf": "pdf",
        "image/bmp": "image",
        "image/jpeg": "image",
        "image/jpg": "image",
        "image/png": "image",
        "image/svg+xml": "image",
        "image/webp": "image",
        "text/csv": "csv",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
        "audio/mp3": "mp34",
        "video/mp4": "mp34",
        "video/mp2t": "mp34"

    }



    return document_mapper[input['file_type']]
 