from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    db_path: str = "cybercrime.db"
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    max_phase: int = 1
    cache_ttl_rss: int = 2
    cache_ttl_html: int = 6
    cache_ttl_mitre: int = 168

    class Config:
        env_prefix = "CYBER_"


settings = Settings()
