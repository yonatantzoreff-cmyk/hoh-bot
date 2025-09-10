from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Twilio
    TWILIO_ACCOUNT_SID: str
    TWILIO_AUTH_TOKEN: str
    TWILIO_WHATSAPP_NUMBER: str  # e.g., 'whatsapp:+1415XXXXXXX'

    # OpenAI (optional fallback for edge cases)
    OPENAI_API_KEY: str | None = None

    # Google
    GOOGLE_SERVICE_ACCOUNT_JSON: str  # the JSON content itself (Render secret)
    GSHEET_NAME: str                  # e.g., 'HOH Events'

    # App
    BASE_URL: str | None = None      # your public Render URL

    class Config:
        env_file = ".env"

settings = Settings()
