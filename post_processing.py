
from promptflow.core import tool


# The inputs section will change based on the arguments of the tool function, after you save the code
# Adding type to arguments and return value will help the system show the types properly
# Please update the function name/signature per need
@tool
def post_processor(pdf_node, img_node, csv_node, xlsx_node, docx_node, audio_video_node):

    for node in [pdf_node, img_node, csv_node, xlsx_node, docx_node, audio_video_node]:
        if node is not None:
            return node

    

