from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


from pydantic import Field, AliasChoices
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    db_host: str = Field(default="127.0.0.1", validation_alias=AliasChoices("DB_HOST", "db_host"))
    db_port: int = Field(default=3307, validation_alias=AliasChoices("DB_PORT", "db_port"))
    db_name: str = Field(default="catalog", validation_alias=AliasChoices("MYSQL_DATABASE", "DB_NAME", "db_name"))
    db_user: str = Field(default="admin", validation_alias=AliasChoices("MYSQL_USER", "DB_USER", "db_user"))
    db_password: str = Field(default="admin123", validation_alias=AliasChoices("MYSQL_PASSWORD", "DB_PASSWORD", "db_password"))

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def db_url(self) -> str:
        return (
            f"mysql+asyncmy://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


settings = Settings()