from smart_device_addiction_manager.database.database_manager import DatabaseManager
from smart_device_addiction_manager.gui.dashboard import SmartDeviceApp


def run_app() -> None:
    db_manager = DatabaseManager()
    db_manager.initialize()
    app = SmartDeviceApp(db_manager)
    app.mainloop()
