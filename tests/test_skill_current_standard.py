from pathlib import Path
import py_compile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "investor-infographic"
SKILL = SKILL_DIR / "SKILL.md"
EDITORIAL_STD = SKILL_DIR / "references" / "editorial-pro-v2-standard.md"
FIVE_GATE = SKILL_DIR / "references" / "five-gate-verification-protocol.md"
TEMPLATE_SYSTEM = SKILL_DIR / "references" / "template-system.md"
AGENT_CONFIG = SKILL_DIR / "agents" / "openai.yaml"
RENDERER = ROOT / "scripts" / "top10_renderer.py"
AUDITOR = ROOT / "scripts" / "post_render_auditor.py"
CHROME_RENDER = ROOT / "scripts" / "render_html_chrome.mjs"


class CurrentSkillStandardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = SKILL.read_text(encoding="utf-8")

    def test_company_default_is_editorial_pro_v2_four_pages(self) -> None:
        for page in ("公司档案", "经营之道", "经营全景", "管理文化"):
            self.assertIn(page, self.text)
        self.assertIn("Editorial Pro v2", self.text)
        self.assertIn("--verify-release", self.text)
        self.assertIn("RELEASE APPROVED", self.text)
        self.assertIn("by 江明", self.text)
        self.assertIn("USD", self.text)

    def test_skill_v2_is_removed(self) -> None:
        self.assertFalse((ROOT / "skills" / "investor-infographic-2").exists())

    def test_editorial_and_five_gate_references_exist_with_hard_rules(self) -> None:
        self.assertTrue(EDITORIAL_STD.is_file())
        ed_text = EDITORIAL_STD.read_text(encoding="utf-8")
        for token in ("#F6F3EC", "2880px", "行业含义：", "可借鉴机制与边界", "by 江明", "ROIC"):
            self.assertIn(token, ed_text)

        self.assertTrue(FIVE_GATE.is_file())
        fg_text = FIVE_GATE.read_text(encoding="utf-8")
        for token in ("as_of", "(company_id, security_id)", "text_data_auditor", "visual_qa_auditor", "independent_signoff.json", "--verify-release", "RELEASE APPROVED"):
            self.assertIn(token, fg_text)

    def test_core_engine_scripts_present_and_valid_python(self) -> None:
        for script in (RENDERER, AUDITOR):
            self.assertTrue(script.is_file(), f"Missing {script}")
            py_compile.compile(str(script), doraise=True)
        self.assertTrue(CHROME_RENDER.is_file())

    def test_template_reference_points_to_editorial_pro_v2(self) -> None:
        reference = TEMPLATE_SYSTEM.read_text(encoding="utf-8")
        for page in ("公司档案", "经营之道", "经营全景", "管理文化"):
            self.assertIn(page, reference)
        self.assertIn("top10_renderer.py", reference)
        self.assertIn("post_render_auditor.py", reference)
        self.assertIn("editorial-pro-v2-standard.md", reference)

    def test_agent_prompt_matches_latest_standard(self) -> None:
        config = AGENT_CONFIG.read_text(encoding="utf-8")
        self.assertIn("Editorial Pro v2", config)
        self.assertIn("五道", config)
        self.assertIn("by 江明", config)


if __name__ == "__main__":
    unittest.main()
