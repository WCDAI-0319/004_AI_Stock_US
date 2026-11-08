import tempfile
import unittest
from pathlib import Path
from tools.governance import validate_dispatch_draft


class DispatchDraftTest(unittest.TestCase):
    def validate(self, body):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "TASK.md"
            path.write_text("# candidate\n" + body, encoding="utf-8")
            validate_dispatch_draft(path)

    def test_two_fields(self):
        self.validate("- **預計交付**：同帳戶淨 NAV\n- **Roadmap 對應**：C1 同條件對照\n")

    def test_later_sections_cannot_supply_fields(self):
        with self.assertRaises(ValueError):
            self.validate("## Notes\n- **預計交付**：NAV\n- **Roadmap 對應**：C1\n")

    def test_missing_blank_duplicate(self):
        valid = "- **預計交付**：NAV\n- **Roadmap 對應**：C1\n"
        for body in (valid.splitlines()[0], valid.replace("NAV", "  "), valid + "- **預計交付**：重複\n"):
            with self.subTest(body=body), self.assertRaises(ValueError):
                self.validate(body)

    def test_semantic_cases_need_publisher_even_when_structurally_valid(self):
        for delivery in ("只改文件", "修一筆財報", "下一單才有成果", "直接驗證已確認阻塞，保留負結果"):
            with self.subTest(delivery=delivery):
                self.assertIsNone(self.validate(f"- **預計交付**：{delivery}\n- **Roadmap 對應**：R2\n"))
