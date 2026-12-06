import json
from pathlib import Path
import unittest

REGISTRY_PATH = Path(__file__).resolve().parent.parent / "data" / "registry.json"

ALLOWED_CATEGORIES = {
    "MCP Server",
    "Agent Tool",
    "Coding Assistant",
    "Agent Plugin",
    "Benchmark / Eval",
}

EXPECTED_REPOS = [
    "morluto/rea",
    "mattpocock/skills",
    "obra/superpowers",
    "affaan-m/ECC",
    "NousResearch/hermes-agent",
    "multica-ai/andrej-karpathy-skills",
    "anomalyco/opencode",
    "firecrawl/firecrawl",
    "DietrichGebert/ponytail",
    "anthropics/skills",
    "msitarzewski/agency-agents",
    "nextlevelbuilder/ui-ux-pro-max-skill",
    "stablyai/orca",
    "farion1231/cc-switch",
    "anthropics/claude-code",
    "Graphify-Labs/graphify",
    "garrytan/gstack",
    "openai/codex",
    "VoltAgent/awesome-design-md",
    "Leonxlnx/taste-skill",
    "JuliusBrussee/caveman",
    "addyosmani/agent-skills",
    "browser-use/browser-use",
    "pbakaus/impeccable",
    "paperclipai/paperclip",
    "Panniantong/Agent-Reach",
    "google-gemini/gemini-cli",
    "tt-a1i/archify",
    "OpenHands/OpenHands",
    "Egonex-AI/Understand-Anything",
    "modelcontextprotocol/servers",
    "unclecode/crawl4ai",
    "career-ops-hq/career-ops",
    "ruvnet/ruflo",
    "hugohe3/ppt-master",
    "headroomlabs-ai/headroom",
    "cline/cline",
    "upstash/context7",
    "coreyhaines31/marketingskills",
    "ChromeDevTools/chrome-devtools-mcp",
    "sickn33/agentic-awesome-skills",
    "Aider-AI/aider",
    "DeusData/codebase-memory-mcp",
    "microsoft/playwright-mcp",
    "AlexsJones/llmfit",
    "DayuanJiang/next-ai-draw-io",
    "github/github-mcp-server",
    "ComposioHQ/composio",
    "promptfoo/promptfoo",
    "xerj-org/xerj",
    "princeton-nlp/SWE-agent",
    "wrong-nebula/forma",
    "SWE-agent/mini-swe-agent",
    "harbor-framework/harbor",
]

CURATOR_PICKS = [
    "obra/superpowers",
    "multica-ai/andrej-karpathy-skills",
    "Egonex-AI/Understand-Anything",
    "hugohe3/ppt-master",
    "AlexsJones/llmfit",
]


class TestRegistrySchema(unittest.TestCase):
    def setUp(self):
        self.assertTrue(
            REGISTRY_PATH.exists(),
            f"Registry file not found at {REGISTRY_PATH}",
        )
        with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
            self.registry = json.load(f)

    def test_registry_is_list(self):
        self.assertIsInstance(self.registry, list, "Registry root must be a list")

    def test_item_count(self):
        self.assertEqual(
            len(self.registry),
            54,
            f"Expected exactly 54 items in registry, found {len(self.registry)}",
        )

    def test_curator_picks_featured(self):
        """Verify the 5 curator-recommended skills have featured: true."""
        featured_repos = [item["repo"] for item in self.registry if item.get("featured")]
        for pick in CURATOR_PICKS:
            self.assertIn(pick, featured_repos, f"Expected {pick} to be marked as featured")

    def test_required_fields_and_types(self):
        required_fields = {
            "id": str,
            "repo": str,
            "name": str,
            "category": str,
            "url": str,
            "tags": list,
            "description": dict,
        }
        for item in self.registry:
            repo_name = item.get("repo", "unknown")
            for field, expected_type in required_fields.items():
                self.assertIn(
                    field,
                    item,
                    f"Item '{repo_name}' is missing required field '{field}'",
                )
                self.assertIsInstance(
                    item[field],
                    expected_type,
                    f"Field '{field}' in '{repo_name}' must be of type {expected_type.__name__}",
                )

    def test_categories_allowed(self):
        for item in self.registry:
            category = item["category"]
            self.assertIn(
                category,
                ALLOWED_CATEGORIES,
                f"Invalid category '{category}' in repo '{item.get('repo')}'. Allowed: {ALLOWED_CATEGORIES}",
            )

    def test_bilingual_descriptions(self):
        for item in self.registry:
            repo_name = item.get("repo", "unknown")
            desc = item.get("description", {})
            self.assertIn(
                "en",
                desc,
                f"Repo '{repo_name}' description missing 'en' key",
            )
            self.assertIn(
                "ko",
                desc,
                f"Repo '{repo_name}' description missing 'ko' key",
            )
            self.assertTrue(
                isinstance(desc["en"], str) and len(desc["en"].strip()) > 10,
                f"Repo '{repo_name}' 'en' description must be meaningful (>10 chars)",
            )
            self.assertTrue(
                isinstance(desc["ko"], str) and len(desc["ko"].strip()) > 10,
                f"Repo '{repo_name}' 'ko' description must be meaningful (>10 chars)",
            )

    def test_tags_format(self):
        for item in self.registry:
            repo_name = item.get("repo", "unknown")
            tags = item.get("tags", [])
            self.assertGreater(
                len(tags), 0, f"Repo '{repo_name}' must have at least one tag"
            )
            for tag in tags:
                self.assertIsInstance(
                    tag, str, f"Tag in '{repo_name}' must be a string"
                )
                self.assertGreater(
                    len(tag.strip()), 0, f"Tag in '{repo_name}' cannot be empty"
                )

    def test_uniqueness_of_ids_and_repos(self):
        ids = [item.get("id") for item in self.registry]
        repos = [item.get("repo") for item in self.registry]
        self.assertEqual(
            len(ids),
            len(set(ids)),
            f"Duplicate IDs found: {[x for x in ids if ids.count(x) > 1]}",
        )
        self.assertEqual(
            len(repos),
            len(set(repos)),
            f"Duplicate repos found: {[x for x in repos if repos.count(x) > 1]}",
        )

    def test_all_expected_repos_present(self):
        present_repos = {item.get("repo") for item in self.registry}
        for expected in EXPECTED_REPOS:
            self.assertIn(
                expected,
                present_repos,
                f"Expected repository '{expected}' not found in registry",
            )

    def test_urls_valid(self):
        for item in self.registry:
            repo = item.get("repo")
            url = item.get("url")
            expected_prefix = f"https://github.com/{repo}"
            self.assertTrue(
                url.startswith(expected_prefix),
                f"URL '{url}' does not match expected prefix '{expected_prefix}'",
            )


if __name__ == "__main__":
    unittest.main()
