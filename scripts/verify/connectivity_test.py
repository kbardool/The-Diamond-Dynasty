from google import genai
from google.genai.types import HttpOptions
import os


# from dotenv import load_dotenv
# load_dotenv(override=True)
# api_key = os.getenv('GOOGLE_API_KEY')
# # Check the key
# if not api_key:
#     print("No API key was found - please head over to the troubleshooting notebook in this folder to identify & fix!")
#     print("An API key was found, but it doesn't start sk-proj-; please check you're using the right key - see troubleshooting notebook")
# elif api_key.strip() != api_key:
#     print("An API key was found, but it looks like it might have space or tab characters at the start or end - please remove them - see troubleshooting notebook")
# else:
#     print("API key found and looks good so far!")
# os.environ["GOOGLE_API_KEY"] = api_key

client = genai.Client(http_options=HttpOptions(api_version="v1"),
                      vertexai=True, project='agentic-project-479011', location='us-central1')
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="How does AI work?",
)
print(response.text)
# Example response:
# Okay, let's break down how AI works. It's a broad field, so I'll focus on the ...
#
# Here's a simplified overview:
# ...