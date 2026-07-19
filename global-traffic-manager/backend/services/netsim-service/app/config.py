from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    fixtures_dir: str = "/app/fixtures"
    grpc_port: int = 50051
    http_port: int = 8000
    traffic_trough_fraction: float = 0.1


settings = Settings()
