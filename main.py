from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from openai import OpenAI
import os

app = FastAPI()

# 🔑 Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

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
    try:
        data = await request.json()
        prompt = data["prompt"]

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert web designer who writes clean HTML and CSS."},
                {"role": "user", "content": f"Create a simple, modern responsive one-page website for: {prompt}"}
            ]
        )

        website_code = response.choices[0].message.content
        return {"code": website_code}
    
    except Exception as e:
        error_msg = str(e)
        if "quota" in error_msg.lower() or "429" in error_msg:
            return JSONResponse(
                status_code=200,
                content={"code": f"❌ Error: Your OpenAI API key has run out of credits.\n\nPlease:\n1. Go to https://platform.openai.com/account/billing\n2. Add credits to your account\n3. Then try again\n\nTechnical details: {error_msg}"}
            )
        else:
            return JSONResponse(
                status_code=200,
                content={"code": f"❌ Error: {error_msg}"}
            )
