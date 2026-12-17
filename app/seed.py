from sqlalchemy import func, select

from app.db.models import Device, Order, ServiceLog
from app.db.session import SessionLocal, init_db


def seed() -> None:
    init_db()
    with SessionLocal() as session:
        if session.scalar(select(func.count()).select_from(Device)):
            return
        session.add_all([
            Device(id="DEV-101", name="Sorter Line A", site="Hub-1", status="degraded"),
            Device(id="DEV-102", name="Conveyor Belt 4", site="Hub-1", status="running"),
            Device(id="DEV-201", name="Palletizer 2", site="Hub-2", status="down"),
            Order(id="ORD-2001", customer="Acme Logistics", status="in_transit"),
            Order(id="ORD-2002", customer="Northwind", status="delayed"),
            ServiceLog(device_id="DEV-101", level="ERROR", message="Diverter 3 timeout"),
            ServiceLog(device_id="DEV-101", level="WARNING", message="Scanner latency high"),
            ServiceLog(device_id="DEV-201", level="CRITICAL", message="Motor overheating"),
        ])
        session.commit()


if __name__ == "__main__":
    seed()
    print("seeded")
