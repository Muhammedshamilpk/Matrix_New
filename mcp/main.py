import os
import sys

# Add current and parent dir to sys.path for robust imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from fastapi import FastAPI
from dotenv import load_dotenv

# Import routers from submodules
from company_tool.main import router as company_router
from email_tool.main import router as email_router
from phone_tool.main import router as phone_router
from name_tool.main import router as name_router
from message_tool.main import router as message_router
from aggregator.main import router as aggregator_router

load_dotenv()

app = FastAPI(title="Unified MCP Service")

# Include routers
app.include_router(company_router)
app.include_router(email_router)
app.include_router(phone_router)
app.include_router(name_router)
app.include_router(message_router)
app.include_router(aggregator_router)

@app.get("/")
def health_check():
    return {"status": "ok", "service": "Unified MCP Service"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9000)
