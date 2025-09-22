from google import genai

def gemini_call(prompt, api_gem_key=None):

    client = genai.Client(location="us-central1")

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
    )
    response_text = response.text

    return response_text

