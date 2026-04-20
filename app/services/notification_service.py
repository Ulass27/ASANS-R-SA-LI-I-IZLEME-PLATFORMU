from __future__ import annotations

from app.core.logging import get_logger
from app.models.sensor_data import FaultEvent

logger = get_logger(__name__)


class NotificationService:
    async def notify_technical_service(self, fault: FaultEvent) -> None:
        logger.warning(
            'Teknik bildirim olusturuldu | asansor=%s sensor=%s kod=%s seviye=%s mesaj=%s',
            fault.elevator_id,
            fault.sensor_type,
            fault.fault_code,
            fault.severity,
            fault.message,
        )
