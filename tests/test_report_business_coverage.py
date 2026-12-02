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
            args = [sys.executable, str(CHECK), str(report), "--core", "invoice", "--core", "refund",
                    "--module", "ledger", "--module", "payments"]
            diagram = ('<figure><svg data-uml="component"><text>支付</text><line x1="20" x2="90"/>'
                       '<text>账本</text></svg><figcaption>支付结果写入账本。</figcaption></figure>')

            def article(kind, key, body, links):
                return (f'<article id="{key}" data-{kind}="{key}"><h3>{key}</h3><p>{body}</p>{links}'
                        '<details class="sources"><summary>实现</summary><a href="billing.py">源码</a></details></article>')

            ledger_link = '<a href="#ledger">账本</a>'
            invoice = article("capability", "invoice", "确认结算后开票", ledger_link)
            refund = article("capability", "refund", "退款后更正余额", ledger_link + '<a href="#payments">支付</a>')
            ledger = article("module", "ledger", "账本保存结算余额", diagram)
            payments = article("module", "payments", "支付适配器提交退款，向调用方返回支付结果", diagram)
            template = (CHECK.parents[1] / "assets/engineering.html").read_text(encoding="utf-8")
            page = (template.replace("{{business_overview}}", invoice + refund)
                    .replace("{{module_design}}", ledger + payments)
                    .replace("{{module_relationship_figure}}", diagram)
                    .replace("{{codebase_guide}}", '<p id="invoice-symbol"><a href="#invoice-rule">规则</a></p>')
                    .replace("{{domain_model}}", '<p id="invoice-rule"><a href="#invoice-symbol">实现</a></p>'))

            def check(html, code, diagnostic):
                report.write_text(html, encoding="utf-8")
                run = subprocess.run(args, capture_output=True, text=True)
                self.assertEqual(run.returncode, code, run.stdout + run.stderr)
                self.assertIn(diagnostic, run.stdout)

            check(page, 0, "Semantic review required")
            check(page.replace(refund, ""), 1, "refund: missing from report")
            check(page.replace(ledger + payments, invoice + refund), 1, "module ledger: missing from report")
            check(page.replace(invoice, "").replace(ledger, invoice + ledger), 1, "expected anchored capability in chapter 02")
            check(page.replace(ledger_link, ""), 1, "invoice: missing link to a module entry")
            check(page.replace(diagram, "", 1), 1, "missing module relationship diagram")
            check(page.replace(ledger, ledger.replace(diagram, "")), 1, "ledger: missing visible captioned UML")
            check(page.replace('data-uml="component"', ''), 1, "missing visible captioned UML")
            check(page.replace('<figcaption>支付结果写入账本。</figcaption>', ''), 1, "missing visible captioned UML")
            check(page.replace(diagram, '<details class="sources">' + diagram + '</details>'), 1, "missing visible captioned UML")
            check(page.replace('class="sources"', ''), 1, "only source evidence may be collapsible")
            check(page.replace('<p>确认结算后开票</p>', ''), 1, "invoice: missing heading or visible explanation")
            (root / "README.md").touch()
            check(page.replace("billing.py", "README.md"), 1, "invoice: missing source link")
            check(page.replace('href="#invoice-rule"', 'href="#domain-model"'), 1, "missing two-way link")
            check(page.replace('data-spkds="03"', 'data-spkds="17"'), 1, "18 SPKDS chapters")
            check(page.replace('href="#ledger"', 'href="#absent"'), 1, "broken internal link")
            check(page.replace(refund, refund + refund), 1, "refund: duplicate entry")
            outside_copy = '<section data-spkds="02">' + refund + '</section>'
            check(page.replace(refund, "").replace("</main>", "</main>" + outside_copy),
                  1, "refund: missing from report")
            check(page.replace(diagram, diagram.replace(' data-uml="component"', ''), 1),
                  0, "Semantic review required")
