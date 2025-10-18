from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import openai, os

app = FastAPI()

# 🔑 Put your OpenAI API key here or in Replit Secrets
openai.api_key = os.getenv("OPENAI_API_KEY")

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
    <head><title>AI Website Generator</title></head>
    <body style="font-family:sans-serif;">
      <h1>AI Website Generator</h1>
      <form id="form">
        <input type="text" id="prompt" placeholder="Describe your website..." style="width:300px;">
        <button type="submit">Generate</button>
      </form>
      <pre id="output" style="white-space:pre-wrap; background:#f2f2f2; padding:10px;"></pre>
      <script>
        form.onsubmit = async (e) => {
          e.preventDefault();
          document.getElementById("output").textContent = "⏳ Generating...";
          const prompt = document.getElementById("prompt").value;
          const res = await fetch("/generate", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({prompt})
          });
          const data = await res.json();
          document.getElementById("output").textContent = data.code;
        };
      </script>
    </body>
    </html>
    """

@app.post("/generate")
async def generate(request: Request):
    data = await request.json()
    prompt = data["prompt"]

    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",  # or gpt-5 if available
        messages=[
            {"role": "system", "content": "You are an expert web designer who writes clean HTML and CSS."},
            {"role": "user", "content": f"Create a simple, modern responsive one-page website for: {prompt}"}
        ]
    )

    website_code = response.choices[0].message.content
    return {"code": website_code}
