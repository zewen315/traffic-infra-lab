from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    netsim_grpc_target: str = "localhost:50051"
    grpc_port: int = 50051
    http_port: int = 8000
    refresh_interval_seconds: float = 10.0


settings = Settings()
