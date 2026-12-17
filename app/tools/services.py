from sqlalchemy import select

from app.db.models import AuditEvent, Device, Order, ServiceLog
from app.db.session import SessionLocal


def list_devices(site: str | None = None) -> dict:
    with SessionLocal() as s:
        query = select(Device)
        if site:
            query = query.where(Device.site == site)
        devices = [
            {"id": d.id, "name": d.name, "site": d.site, "status": d.status}
            for d in s.scalars(query)
        ]
        return {"devices": devices}


def get_device_status(device_id: str) -> dict:
    with SessionLocal() as s:
        d = s.get(Device, device_id)
        if d is None:
            return {"error": f"device {device_id} not found"}
        return {"id": d.id, "name": d.name, "site": d.site, "status": d.status}


def get_service_errors(device_id: str, limit: int = 10) -> dict:
    with SessionLocal() as s:
        query = (
            select(ServiceLog)
            .where(ServiceLog.device_id == device_id, ServiceLog.level.in_(["ERROR", "CRITICAL"]))
            .order_by(ServiceLog.created_at.desc())
            .limit(min(max(limit, 1), 50))
        )
        errors = [
            {"level": log.level, "message": log.message, "at": log.created_at.isoformat()}
            for log in s.scalars(query)
        ]
        return {"device_id": device_id, "errors": errors}


def get_order_status(order_id: str) -> dict:
    with SessionLocal() as s:
        o = s.get(Order, order_id)
        if o is None:
            return {"error": f"order {order_id} not found"}
        return {"id": o.id, "customer": o.customer, "status": o.status, "updated_at": o.updated_at.isoformat()}


def request_device_restart(device_id: str) -> dict:
    with SessionLocal() as s:
        if s.get(Device, device_id) is None:
            return {"error": f"device {device_id} not found"}
    # Records intent only. A real restart goes through the plant control system with operator confirmation.
    return {"device_id": device_id, "result": "restart request recorded; awaiting operator confirmation"}


def write_audit(actor: str, action: str, detail: str) -> None:
    with SessionLocal() as s:
        s.add(AuditEvent(actor=actor, action=action, detail=detail))
        s.commit()
