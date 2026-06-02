import json
import os
import requests

_DEFAULT_BASE_URL = "http://localhost:35353"


class OmniloginClient:
    def __init__(self, config_path="config.json"):
        config = {}
        if os.path.exists(config_path):
            with open(config_path) as f:
                config = json.load(f)
        self.base_url = config.get("omnilogin_url", _DEFAULT_BASE_URL).rstrip("/")
        self.session = requests.Session()

    def _get(self, path, params=None, timeout=10):
        try:
            resp = self.session.get(f"{self.base_url}{path}", params=params, timeout=timeout)
            resp.raise_for_status()
            return resp.json()
        except requests.ConnectionError:
            raise ConnectionError(
                f"Không thể kết nối Omnilogin tại {self.base_url}. Hãy chắc chắn Omnilogin đang chạy."
            )

    def sync_profiles(self, db):
        """Fetch all profiles from Omnilogin and sync to DB. Deactivates removed profiles."""
        page = 1
        page_size = 50
        all_profiles = []

        while True:
            data = self._get("/profiles", params={"page": page, "pageSize": page_size})
            docs = data.get("docs", [])
            all_profiles.extend(docs)
            if len(all_profiles) >= data.get("total", 0) or not docs:
                break
            page += 1

        for profile in all_profiles:
            db.add_profile(str(profile["id"]), profile["name"])

        active_ids = [str(p["id"]) for p in all_profiles]
        deactivated = db.deactivate_profiles_not_in(active_ids)

        print(f"[Omnilogin] Synced {len(all_profiles)} profiles. Deactivated {deactivated}.")
        return all_profiles

    def open_profile(self, profile_id, headless=False):
        """Open browser for a profile. Returns response dict with remote_debug_address."""
        params = {"profile_id": str(profile_id)}
        if headless:
            params["headless"] = "true"
        # Opening a browser can take time — use a longer timeout
        return self._get("/open", params=params, timeout=60)

    def close_profile(self, profile_id):
        """Close browser for a profile. Returns True if closed."""
        result = self._get(f"/stop/{profile_id}")
        return result.get("closed", False)

    def is_active(self, profile_id):
        """Check if browser is currently open for a profile. Returns bool."""
        return self._get(f"/active/{profile_id}")

    def list_ai_apps(self):
        """List all AI Apps in Omnilogin. Returns list of app dicts."""
        return self._get("/ai-app")

    def run_ai_app(self, app_id, profile_id, input_values: dict):
        """Run an AI App against a profile. Returns {ok, error}."""
        try:
            resp = self.session.post(
                f"{self.base_url}/ai-app/{app_id}/run",
                json={
                    "mode": "debug",
                    "profileId": int(profile_id),
                    "inputValues": input_values,
                },
                timeout=600,  # upload can take a long time
            )
            resp.raise_for_status()
            return resp.json()
        except requests.ConnectionError:
            raise ConnectionError(
                f"Không thể kết nối Omnilogin tại {self.base_url}. Hãy chắc chắn Omnilogin đang chạy."
            )
