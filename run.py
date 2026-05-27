import asyncio
import uvicorn
from app.db.init_db import initialize_database
from app.config import settings

if __name__ == "__main__":
    asyncio.run(initialize_database(settings.db_path))
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
