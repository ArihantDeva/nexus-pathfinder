import os


class Settings:
    def __init__(self) -> None:
        self.ai_mode = os.getenv("AI_MODE", "mock")
        self.cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
        self.simulation_event_delay_ms = int(os.getenv("SIMULATION_EVENT_DELAY_MS", "350"))

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
