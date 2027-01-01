from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Carrega as configurações da aplicação a partir de variáveis de ambiente
    ou de um arquivo .env. A padronização dos nomes é POSTGRES_*.

    Valores padrão permitem iniciar a API em modo standalone (app gerador
    de treinos em `/` e `/treinos/*`) mesmo sem um Postgres ativo.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "workout_user"
    POSTGRES_PASSWORD: str = "workout_password"
    POSTGRES_DB: str = "workout_db"

    @property
    def DATABASE_URL(self) -> str:
        """
        Monta a URL de conexão com o banco de dados dinamicamente a partir
        das outras configurações.
        """
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )


settings = Settings()
