"""Offline structural contracts for the local n8n -> Postiz templates."""
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / "n8n_workflows"
FILES = (
    "workflow_a_video_intake.json",
    "workflow_b_product_carousel.json",
    "workflow_c_reconciliation.json",
)
LEGACY_COMBINED_WORKFLOW = ROOT / "omni_platform" / "workflows" / "05_omnistu_content_autopilot" / "content_01_omnistu_video_intake_postiz_scheduler.json"


def read_workflow(filename):
    return json.loads((WORKFLOWS / filename).read_text(encoding="utf-8"))


class DistributionWorkflowTests(unittest.TestCase):
    def test_legacy_combined_flow_is_explicitly_deprecated_and_inactive(self):
        workflow = json.loads(LEGACY_COMBINED_WORKFLOW.read_text(encoding="utf-8"))
        self.assertFalse(workflow.get("active", True))
        self.assertTrue(workflow["name"].startswith("DEPRECATED -"))
        request = next(node for node in workflow["nodes"] if node.get("name") == "Dispatch to Postiz Production API")
        self.assertFalse(request.get("credentials"))

    def test_all_templates_are_parseable_inactive_and_have_valid_graphs(self):
        for filename in FILES:
            with self.subTest(filename=filename):
                workflow = read_workflow(filename)
                self.assertFalse(workflow.get("active", False))
                names = {node["name"] for node in workflow["nodes"]}
                for source, outputs in workflow["connections"].items():
                    self.assertIn(source, names)
                    for output_group in outputs.get("main", []):
                        for link in output_group:
                            self.assertIn(link["node"], names)

    def test_intake_webhooks_require_header_auth(self):
        for filename in FILES[:2]:
            workflow = read_workflow(filename)
            webhooks = [n for n in workflow["nodes"] if n["type"] == "n8n-nodes-base.webhook"]
            self.assertEqual(len(webhooks), 1)
            self.assertEqual(webhooks[0]["parameters"].get("authentication"), "headerAuth")
            self.assertEqual(webhooks[0]["credentials"]["httpHeaderAuth"]["name"], "Campaign Webhook Secret")

    def test_schedule_templates_use_postiz_public_api_contract_and_allowlist(self):
        for filename in FILES[:2]:
            with self.subTest(filename=filename):
                workflow = read_workflow(filename)
                code = next(n["parameters"]["jsCode"] for n in workflow["nodes"] if n["type"] == "n8n-nodes-base.code")
                request = next(n["parameters"] for n in workflow["nodes"] if n["type"] == "n8n-nodes-base.httpRequest")
                self.assertEqual(request["url"], "https://YOUR-POSTIZ-HOST/api/public/v1/posts")
                headers = {h["name"]: h["value"] for h in request["headerParameters"]["parameters"]}
                self.assertNotIn("Authorization", headers)
                self.assertEqual(request["authentication"], "genericCredentialType")
                self.assertEqual(request["genericAuthType"], "httpHeaderAuth")
                self.assertEqual(next(n for n in workflow["nodes"] if n["type"] == "n8n-nodes-base.httpRequest")["credentials"]["httpHeaderAuth"]["name"], "Postiz Raw API Key")
                self.assertEqual(request["jsonBody"], "={{$json.postizPayload}}")
                self.assertIn("const allowedIds = []", code)
                self.assertIn("Add verified Postiz integration IDs", code)
                self.assertNotIn("$env", json.dumps(workflow))
                self.assertIn("integration: { id: integrationId }", code)
                self.assertIn("settings: { ...(destination.settings || {}), __type: provider }", code)
                self.assertIn("pre-uploaded Postiz media objects", code)
                self.assertNotIn("n8n-nodes-base.executeCommand", [n["type"] for n in workflow["nodes"]])

    def test_reconciliation_is_read_only_and_uses_supported_post_list_contract(self):
        workflow = read_workflow(FILES[2])
        request = next(n["parameters"] for n in workflow["nodes"] if n["type"] == "n8n-nodes-base.httpRequest")
        self.assertEqual(request["method"], "GET")
        self.assertEqual(request["url"], "https://YOUR-POSTIZ-HOST/api/public/v1/posts")
        self.assertEqual(request["authentication"], "genericCredentialType")
        self.assertEqual(request["genericAuthType"], "httpHeaderAuth")
        query_names = {p["name"] for p in request["queryParameters"]["parameters"]}
        self.assertEqual(query_names, {"startDate", "endDate"})
        self.assertNotIn("/reschedule", json.dumps(workflow))
        self.assertIn("No Automatic Retry", json.dumps(workflow))


if __name__ == "__main__":
    unittest.main()
