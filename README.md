# ClearPixel AI Upscaler

Streamlit image upscaler powered by `nightmareai/real-esrgan` on Replicate.

## Features
- PNG, JPG, JPEG, WEBP and BMP uploads
- Real-ESRGAN 2x, 4x and 8x enhancement
- Optional GFPGAN face restoration
- Before/after and zoomed crop previews
- PNG download

## 1. Configure the API token

Create a Replicate API token from your Replicate account. Do not commit it to GitHub.

For local development, create `.streamlit/secrets.toml`:

```toml
REPLICATE_API_TOKEN = "r8_your_token_here"
```

For Streamlit Community Cloud, open the app's **Settings → Secrets** and paste the same TOML line there.

## 2. Run locally

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## 3. Deploy to Streamlit Community Cloud

1. Create a GitHub repository and upload all files in this folder.
2. Visit https://share.streamlit.io and sign in with GitHub.
3. Select **Create app**, then choose your repository, branch, and `app.py`.
4. In **Advanced settings → Secrets**, add `REPLICATE_API_TOKEN = "r8_..."`.
5. Deploy.

Streamlit Community Cloud deploys from GitHub. Keep `.streamlit/secrets.toml` out of the repository.

## Costs and privacy

Replicate's Real-ESRGAN model is a hosted inference API and may charge per output image. Uploaded images are sent to Replicate for processing. Do not upload sensitive images unless you are comfortable with the provider's data handling terms.
