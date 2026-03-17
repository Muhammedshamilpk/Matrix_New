@echo off
echo Starting MatrixLead Agents Service on Port 8010...
cd agents
python -m uvicorn agent_runner:app --host 127.0.0.1 --port 8010 --reload
pause
