from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).parent.parent


class LLMConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LLM_", env_file=ROOT_DIR / ".env", extra="ignore")

    BASE_URL: str = Field(description="Эндпоинт для доступа к LLM")
    API_KEY: str = Field(description="Ключ для доступа к LLM")
    MODEL: str = Field(description="Название модели LLM")


class SearXNGConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SEARXNG_", env_file=ROOT_DIR / ".env", extra="ignore")

    BASE_URL: str = Field(default="http://localhost:8080", description="Адрес локального SearXNG")


class SerperConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SERPER_", env_file=ROOT_DIR / ".env", extra="ignore")

    API_KEY: str = Field(default="", description="Ключ API Serper")


class TavilyConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TAVILY_", env_file=ROOT_DIR / ".env", extra="ignore")

    API_KEY: str = Field(default="", description="Ключ API Tavily")


class TinyFishConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TINYFISH_", env_file=ROOT_DIR / ".env", extra="ignore")

    API_KEY: str = Field(default="", description="Ключ API TinyFish")


class FireCrawlConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="FIRECRAWL_", env_file=ROOT_DIR / ".env", extra="ignore")

    API_KEY: str = Field(default="", description="Ключ API FireCrawl")


class PostgresConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="POSTGRES_", env_file=ROOT_DIR / ".env", extra="ignore")

    HOST: str = Field(default="localhost", description="Хост PostgreSQL")
    PORT: int = Field(default=5433, description="Порт PostgreSQL (см. docker-compose.yaml)")
    USER: str = Field(default="postgres", description="Пользователь PostgreSQL")
    PASSWORD: str = Field(default="password", description="Пароль PostgreSQL")
    DB: str = Field(default="postgres", description="Название базы данных PostgreSQL")

    def connect_kwargs(self) -> dict:
        return {"host": self.HOST, "port": self.PORT, "user": self.USER, "password": self.PASSWORD, "dbname": self.DB}


class ProductionConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="PRODUCTION_", env_file=ROOT_DIR / ".env", extra="ignore")

    REDIS_URL: str = Field(default="redis://localhost:6380/0", description="Адрес Redis Stack для кэша и истории чатов")
    MLFLOW_TRACKING_URI: str = Field(default="http://localhost:5000", description="Адрес MLflow для трейсинга")
    MLFLOW_EXPERIMENT: str = Field(default="production-rag", description="Эксперимент MLflow для трейсов")
    METRICS_PORT: int = Field(default=8002, description="Порт HTTP-эндпоинта /metrics")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="", env_file=ROOT_DIR / ".env", extra="ignore")

    llm: LLMConfig = LLMConfig()
    searxng: SearXNGConfig = SearXNGConfig()
    serper: SerperConfig = SerperConfig()
    tavily: TavilyConfig = TavilyConfig()
    tinyfish: TinyFishConfig = TinyFishConfig()
    firecrawl: FireCrawlConfig = FireCrawlConfig()
    postgres: PostgresConfig = PostgresConfig()
    production: ProductionConfig = ProductionConfig()

    HF_TOKEN: str = Field(default="...", description="Токен доступа Hugging Face")


settings = Settings()

DATASETS_DIR = Path(__file__).parent / "datasets"
