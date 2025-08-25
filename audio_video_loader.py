


# The inputs section will change based on the arguments of the tool function, after you save the code
# Adding type to arguments and return value will help the system show the types properly
# Please update the function name/signature per need
# ---------------------------------------------------------
# Copyright (c) Microsoft Corporation. All rights reserved.
# ---------------------------------------------------------

import base64
import requests
import tempfile
import librosa
import math
import os
import io
import soundfile as sf
from promptflow.core import tool
from moviepy import VideoFileClip
from dotenv import load_dotenv
load_dotenv()



def _extract_audio(file_data, file_type):


    if file_type == "video/mp4":
        video_suffix = ".mp4"
    elif file_type == "video/mp2t":
        video_suffix = ".mts"
    video_bytes = base64.b64decode(file_data)
    with tempfile.NamedTemporaryFile(suffix=video_suffix, delete=False) as video_file:
        video_file.write(video_bytes)
        video_path = video_file.name

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as audio_file:
        audio_path = audio_file.name

    video = VideoFileClip(video_path)
    audio = video.audio
    audio.write_audiofile(audio_path, codec="mp3")
    audio.close()
    video.close()

    with open(audio_path, "rb") as f:
        audio_base64 = base64.b64encode(f.read()).decode("utf-8")

    return audio_base64



def _transcribe_audio(file_data, file_name=None):

        api_url = os.getenv("AZURE_OPENAI_GPT4O_TRANSCRIBE")
        api_key = os.getenv("AZURE_OPENAI_GPT4O_TRANSCRIBE_KEY")

        headers = { "Authorization": f"Bearer {api_key}"}

        files = {"file": ("audio.mp3", file_data, "audio/mpeg")}
                    
        data = {"model": "gpt-4o-transcribe"}

        response = requests.post(api_url, headers=headers, files=files, data=data)        

        return response

         
@tool
def my_python_tool(input: dict):
    

    transcript = ""
    if not input or 'file_data' not in input:
        return {'error': 'Missing "file_data"'}
    
    try:
        
        file_data_base64 = input['file_data']
        if input['file_type'] == "video/mp2t" or input['file_type'] == "video/mp4":
            file_data_base64 = _extract_audio(input['file_data'], input['file_type'])

        file_bytes = base64.b64decode(file_data_base64)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            temp_file.write(file_bytes)
            temp_file_path = temp_file.name

        try:
            y, sr = librosa.load(temp_file_path, sr=None)
            chunk_duration_sec = 15 * 60
            #fast_y = librosa.effects.time_stretch(y, rate=1.5)
            fast_y = y
            
            total_duration_sec = len(fast_y) / sr
            

            if total_duration_sec > chunk_duration_sec:
                print(f"Total duration: {total_duration_sec:.2f} seconds")
                num_chunks = math.ceil(total_duration_sec / chunk_duration_sec)
                print(f"{num_chunks} chunks will be processed")
        

                for i in range(num_chunks):
                    print(f"Processing chunk {i + 1} of {num_chunks}")
                    start_sample = int(i * chunk_duration_sec * sr)
                    end_sample = int(min((i + 1) * chunk_duration_sec * sr, len(fast_y)))
                    chunk = fast_y[start_sample:end_sample]

                    buffer = io.BytesIO()
                    sf.write(buffer, chunk, sr, format='mp3')
                    buffer.seek(0)
                    

                    # Sending API request to the transcription service
                    response = _transcribe_audio(buffer, f"{input['file_name']}")

                    if response.status_code == 200:
                        response_data = response.json()
                        if 'text' in response_data:
                            print(f"Chunk {i + 1} transcription completed.")
                            transcript += response_data['text'] + " "
                         
            else:
                print(f"Total duration: {total_duration_sec:.2f} seconds, processing the entire audio.")
                buffer = io.BytesIO()
                sf.write(buffer, fast_y, sr, format='mp3')
                buffer.seek(0)
                response = _transcribe_audio(buffer, f"{input['file_name']}")

                if response.status_code == 200:
                    response_data = response.json()
                    if 'text' in response_data:
                        print("Transcription completed for the entire audio.")
                        transcript = response_data['text']
            
            return transcript
            # return response.json()


        except Exception as e:
            return {'error': 'Error in transcribing audio-LVL2: ' + str(e)}

    except Exception as e:
        return {'error': f"Error processing the file-LVL1: {str(e)}"}






 