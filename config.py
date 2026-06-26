from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str = Field(..., alias="ANTHROPIC_API_KEY")
    google_sheet_id: str = Field(..., alias="GOOGLE_SHEET_ID")
    google_credentials_path: str = Field("credentials.json", alias="GOOGLE_CREDENTIALS_PATH")
    sheet_tab_name: str = Field("", alias="SHEET_TAB_NAME")
    api_key: str = Field(..., alias="API_KEY")

    model_config = {"env_file": ".env", "populate_by_name": True}


settings = Settings()
