import asyncio
import logging
from datetime import datetime, timezone
import os
import json
import aiohttp

from libs.common.settings import settings
from libs.common.kafka import create_consumer, create_producer

logger = logging.getLogger("alert-engine")


def rule_trigger(f: dict) -> tuple[bool, list[str], float]:
    rules = []
    score = float(f.get("smoke_score", 0))
    gust_ms = float(f.get("wind_ms", 0))  # gust not available in stub; use wind
    rh = float(f.get("rh", 100))

    if score > 0.6:
        rules.append("smoke_score>0.6")
    if gust_ms > 8:
        rules.append("gust_ms>8")
    if rh < 45:
        rules.append("rh<45")

    ok = len(rules) == 3
    return ok, rules, score


async def post_slack(webhook: str, text: str) -> None:
    async with aiohttp.ClientSession() as session:
        try:
            await session.post(webhook, json={"text": text}, timeout=10)
        except Exception as e:
            logger.warning("Slack post failed: %s", e)


async def run() -> None:
    logging.basicConfig(level=logging.INFO)
    consumer = await create_consumer(settings.kafka_broker, "features.fused", group_id="alert-engine")
    producer = await create_producer(settings.kafka_broker)

    last_alert_ts = 0.0
    debounce_seconds = 600.0

    try:
        async for msg in consumer:
            f = msg.value
            ok, fired_rules, score = rule_trigger(f)
            now = datetime.now(timezone.utc)
            if ok and (now.timestamp() - last_alert_ts) > debounce_seconds:
                alert = {
                    "aoi_id": f.get("aoi_id", "unknown"),
                    "ts": f.get("ts", now.isoformat()),
                    "type": "wildfire_smoke",
                    "score": score,
                    "rules": fired_rules,
                }
                await producer.send_and_wait("alerts.fired", value=alert)
                last_alert_ts = now.timestamp()
                logger.info("emitted alerts.fired score=%.2f", score)
                if settings.alert_slack_webhook:
                    await post_slack(settings.alert_slack_webhook, f":rotating_light: Alert {alert}")
    finally:
        await producer.stop()
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(run()) 