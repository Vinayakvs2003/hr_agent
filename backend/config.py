from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = ""
    database_url: str = "sqlite+aiosqlite:///./hr_agent.db"
    resend_api_key: str = ""
    hr_email: str = "hr@company.com"
    secret_key: str = "changeme"
    chroma_persist_dir: str = "./chroma_db"
    frontend_url: str = "http://localhost:5173"

    class Config:
        env_file = ".env"


settings = Settings()
