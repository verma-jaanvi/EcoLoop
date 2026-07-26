import subprocess
import sys

tests = [
    ('1. FastAPI Backend', "import sys; sys.path.insert(0, 'src/services/fastapi_backend/src'); sys.path.insert(0, 'src'); import main; app = main.create_app(); from starlette.testclient import TestClient; c = TestClient(app); r = c.get('/health'); assert r.status_code == 200; print('OK')"),
    ('2. MCP Server', "import sys; sys.path.insert(0, 'src/services/mcp_server/src'); sys.path.insert(0, 'src'); from use_cases.registry import ToolRegistry; r = ToolRegistry(); print('OK')"),
    ('3. Safety Engine', "import sys; sys.path.insert(0, 'src/services/safety_engine/src'); sys.path.insert(0, 'src'); from domain.comfort_evaluator import IComfortEvaluator; print('OK')"),
    ('4. Digital Twin Service', "import sys; sys.path.insert(0, 'src/services/digital_twin/src'); sys.path.insert(0, 'src'); from domain.dtos import SimulationConfigDTO; from adapters.energyplus_runner import EnergyPlusRunner; r = EnergyPlusRunner(); print('OK')"),
    ('5. Agent Framework', "import sys; sys.path.insert(0, 'src'); from agent_framework.domain.base import BaseAgent; from agent_framework.use_cases.autonomous_bms_agent import AutonomousBMSAgent; print('OK')"),
    ('6. Streamlit Dashboard', "import sys; sys.path.insert(0, 'src/services/streamlit_dashboard'); sys.path.insert(0, 'src'); from config import DashboardSettings; from core.api_client import APIClient; print('OK')"),
]

print("================ ISOLATED MICROSERVICE RUNTIME TEST ================")
all_passed = True
for name, code in tests:
    cmd = [sys.executable, "-c", code]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and 'OK' in res.stdout:
        print(f"[PASS] {name}: Clean execution!")
    else:
        print(f"[FAIL] {name}:\n  stdout: {res.stdout.strip()}\n  stderr: {res.stderr.strip()}")
        all_passed = False

print("====================================================================")
if all_passed:
    print("SUCCESS: ALL 6 MICROSERVICES PASSED WITH ZERO ERRORS!")
else:
    print("FAILURE: SOME MICROSERVICES HAD ERRORS!")
