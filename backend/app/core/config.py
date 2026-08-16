from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./dev.db"
    jwt_secret: str = "change-this-secret"
    access_token_expire_minutes: int = 480
    storage_path: str = "./storage"
    max_file_size_mb: int = 50
    allowed_file_extensions: str = ".pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.txt,.zip,.rar,.7z,.png,.jpg,.jpeg"
    owner_email: str = "putinzena@gmail.com"
    cors_origins: str = "http://localhost:8080"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_extensions(self):
        return {x.strip().lower() for x in self.allowed_file_extensions.split(",") if x.strip()}

    @property
    def cors_list(self):
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

settings = Settings()
