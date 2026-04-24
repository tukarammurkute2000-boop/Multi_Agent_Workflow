import httpx

BASE_URL = "http://localhost:8000"
TIMEOUT = 30.0


class VenturePilotClient:
    def __init__(self, token: str = ""):
        self._headers = {"Authorization": f"Bearer {token}"} if token else {}

    # ── internal helpers ─────────────────────────────────────────────────────

    def _get(self, path: str) -> dict | list:
        try:
            with httpx.Client(timeout=TIMEOUT) as c:
                r = c.get(f"{BASE_URL}{path}", headers=self._headers)
                r.raise_for_status()
                return r.json()
        except httpx.ConnectError:
            return {"error": "API server is not running. Start it with: python server.py"}
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
        except Exception as e:
            return {"error": str(e)}

    def _post(self, path: str, data: dict = None) -> dict:
        try:
            with httpx.Client(timeout=TIMEOUT) as c:
                r = c.post(f"{BASE_URL}{path}", json=data or {}, headers=self._headers)
                r.raise_for_status()
                return r.json()
        except httpx.ConnectError:
            return {"error": "API server is not running. Start it with: python server.py"}
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}
        except Exception as e:
            return {"error": str(e)}

    def _delete(self, path: str) -> bool:
        try:
            with httpx.Client(timeout=TIMEOUT) as c:
                r = c.delete(f"{BASE_URL}{path}", headers=self._headers)
                return r.status_code == 204
        except Exception:
            return False

    # ── health ───────────────────────────────────────────────────────────────

    def health(self) -> dict:
        return self._get("/health")

    # ── state / data ─────────────────────────────────────────────────────────

    def get_state(self) -> dict:
        return self._get("/api/v1/state")

    def get_startups(self) -> list:
        result = self._get("/api/v1/startups")
        return result if isinstance(result, list) else []

    def get_scored_startups(self) -> list:
        result = self._get("/api/v1/scored-startups")
        return result if isinstance(result, list) else []

    def get_pipeline(self) -> list:
        result = self._get("/api/v1/pipeline")
        return result if isinstance(result, list) else []

    # ── orchestration ─────────────────────────────────────────────────────────

    def start_run(self, fund_config: dict, user_role: str, demo_day_complete: bool = False) -> dict:
        return self._post("/api/v1/orchestrate", {
            "fund_config": fund_config,
            "user_role": user_role,
            "demo_day_complete": demo_day_complete,
        })

    def list_runs(self) -> list:
        result = self._get("/api/v1/orchestrate")
        return result if isinstance(result, list) else []

    def get_run(self, run_id: str) -> dict:
        return self._get(f"/api/v1/orchestrate/{run_id}")

    def delete_run(self, run_id: str) -> bool:
        return self._delete(f"/api/v1/orchestrate/{run_id}")

    # ── individual agents ─────────────────────────────────────────────────────

    def run_agent(self, agent_path: str, payload: dict = None) -> dict:
        return self._post(f"/api/v1/agents/{agent_path}", payload or {})
