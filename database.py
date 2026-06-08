from bot.database.sqlite import Database as DatabaseManager, db

Database = DatabaseManager

__all__ = ["DatabaseManager", "Database", "db"]
