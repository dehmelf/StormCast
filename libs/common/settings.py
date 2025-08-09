from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    s3_endpoint: str = Field(alias="S3_ENDPOINT")
    s3_bucket_raw: str = Field(alias="S3_BUCKET_RAW")
    s3_bucket_proc: str = Field(alias="S3_BUCKET_PROC")
    s3_access_key: str = Field(alias="S3_ACCESS_KEY")
    s3_secret_key: str = Field(alias="S3_SECRET_KEY")

    database_url: str = Field(alias="DATABASE_URL")
    kafka_broker: str = Field(alias="KAFKA_BROKER")

    goes_aws_bucket: str = Field(alias="GOES_AWS_BUCKET")
    goes_product: str = Field(alias="GOES_PRODUCT")
    goes_region: str = Field(alias="GOES_REGION")
    aoi_bbox: str = Field(alias="AOI_BBOX")

    stations_provider: str = Field(alias="STATIONS_PROVIDER")
    owm_api_key: Optional[str] = Field(default=None, alias="OWM_API_KEY")

    alert_slack_webhook: Optional[str] = Field(default=None, alias="ALERT_SLACK_WEBHOOK")

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()  # type: ignore[arg-type] 