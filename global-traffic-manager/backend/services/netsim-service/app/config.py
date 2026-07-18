from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    fixtures_dir: str = "/app/fixtures"

    # How often the capacity-drift background task ticks, and how far
    # current_rps is allowed to wander per tick as a fraction of a pop's
    # max_rps. Kept small on purpose - natural drift should never be enough
    # to cross the capacity threshold on its own, only POST /scenario should.
    drift_interval_seconds: float = 5.0
    drift_fraction: float = 0.02


settings = Settings()
