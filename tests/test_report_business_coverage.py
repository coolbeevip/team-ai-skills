import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CHECK = Path(__file__).resolve().parents[1] / "skills/codebase/team-codebase-report/scripts/check_business_coverage.py"


class BusinessCoverageCLI(unittest.TestCase):
    def test_review_and_refine_against_independent_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = root / "report.html"
            (root / "billing.py").touch()
            args = [sys.executable, str(CHECK), str(report), "--core", "invoice", "--core", "refund"]
            invoice = '<article data-capability="invoice"><h3>开票</h3><p>确认结算后生成发票。</p><a href="billing.py">实现</a></article>'
            refund = '<article data-capability="refund"><h3>退款</h3><details><p>批准后退款。</p><a href="missing.py">实现</a></details></article>'

            def check(html, code, diagnostic):
                report.write_text(f"<main>{html}</main>", encoding="utf-8")
                run = subprocess.run(args, capture_output=True, text=True)
                self.assertEqual(run.returncode, code, run.stdout + run.stderr)
                self.assertIn(diagnostic, run.stdout)

            check(invoice, 1, "refund: missing from report")
            check(invoice + refund, 1, "refund: missing heading or visible explanation")
            refund = refund.replace("<details><p>", "<p>").replace("</p><a", "</p><details><a")
            check(invoice + refund, 1, "refund: missing source link")
            refund = refund.replace("missing.py", "billing.py")
            check(invoice + refund, 1, "refund: missing visible captioned UML")
            diagram = (
                '<p>确认后进入处理队列。</p>'
                '<figure><svg data-uml="state"><text>待确认</text><line x1="20" x2="90"/>'
                '<text>处理中</text></svg><figcaption>确认触发处理。</figcaption></figure>'
            )
            invoice = invoice.replace("</article>", diagram + "</article>")
            refund = refund.replace("</article>", diagram + "</article>")
            check(invoice + refund.replace('data-uml="state"', ''), 1, "refund: missing visible")
            check(invoice + refund.replace("<figcaption>确认触发处理。</figcaption>", ''), 1, "refund: missing visible")
            check(invoice + refund, 1, "only source evidence may be collapsible")
            refund = refund.replace("<details><a", '<details class="sources"><summary>源码依据</summary><a')
            check(invoice + refund.replace(diagram, '<details open class="sources">' + diagram + '</details>'), 1, "refund: missing visible")
            check(invoice + refund, 0, "Semantic review required")
            check(invoice + refund + refund, 1, "refund: duplicate entry")
