import logging

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv

from main import run_once

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
logger = logging.getLogger(__name__)


def scheduled_job() -> None:
    logger.info("뉴스 브리핑 작업 시작")
    try:
        report = run_once()
        logger.info(f"완료: {report}")
    except Exception as exc:  # 실패해도 스케줄러는 계속 살아 있어야 한다.
        logger.exception(f"실패: {exc}")


def main() -> None:
    load_dotenv()
    scheduler = BlockingScheduler(timezone="Asia/Seoul")
    scheduler.add_job(
        scheduled_job,
        trigger=CronTrigger(hour=8, minute=0, timezone="Asia/Seoul"),  # 매일 오전 8시
        id="daily_news_briefing",
        replace_existing=True,
    )
    logger.info("스케줄러 시작. 매일 08:00 KST 실행 예정.")
    scheduler.start()


if __name__ == "__main__":
    main()
