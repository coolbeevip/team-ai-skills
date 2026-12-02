import argparse
import re
import subprocess
import tempfile
from pathlib import Path


TEMPLATE = Path(__file__).resolve().parents[2] / "skills/codebase/team-codebase-report/assets/engineering.html"
CHECK = """<script>
const sidebar = document.querySelector('details.index');
const main = document.querySelector('main');
const toggle = sidebar.querySelector('summary');
const width = () => main.getBoundingClientRect().width;
const expanded = width();
const fits = () => document.documentElement.scrollWidth === document.documentElement.clientWidth;
const beside = sidebar.open && sidebar.getBoundingClientRect().right <= main.getBoundingClientRect().left;
const branch = sidebar.querySelector('a[href="#module-design"]').closest('li');
const arrow = branch.querySelector(':scope > button');
const childList = branch.querySelector(':scope > ul');
const deepLink = branch.querySelector(':scope > a').getAttribute('aria-current') === 'location' &&
  arrow?.getAttribute('aria-expanded') === 'true' &&
  [...sidebar.querySelectorAll('nav button')].filter(b => b !== arrow).every(b => b.getAttribute('aria-expanded') === 'false');
const leaf = [...sidebar.querySelectorAll('nav > ul > li')].every(row =>
  !!row.querySelector(':scope > button') === !!row.querySelector(':scope > ul a'));
arrow.click();
const collapsed = childList.hidden && location.hash === '#module-design';
toggle.click();
const gained = !sidebar.open && width() > expanded && sidebar.offsetWidth <= 48 && fits();
toggle.click();
const restored = childList.hidden;
branch.querySelector(':scope > a').click();
const chapterOpened = !childList.hidden;
const links = [...sidebar.querySelectorAll('nav a')];
const jump = links.length > 0 && links.every(a => {
  a.click();
  return location.hash === a.hash && document.getElementById(a.hash.slice(1));
});
const modules = [...main.querySelectorAll('article[data-module]')];
const hierarchy = [...main.querySelectorAll('section[id]')].every(section => {
  const item = [...sidebar.querySelectorAll('nav > ul > li')].find(li =>
    li.querySelector(':scope > a')?.hash === '#' + section.id);
  if (!item) return false;
  const children = [...item.querySelectorAll(':scope > ul > li > a')];
  return [...section.querySelectorAll('h3')].every(h => children.some(a => {
    const target = document.getElementById(a.hash.slice(1));
    return target === h || (target?.contains(h) && target !== section);
  }));
});
const visible = modules.every(article => {
  const svg = article.querySelector('figure svg[data-uml]');
  if (!svg || svg.closest('details') || !svg.getBoundingClientRect().width) return false;
  const box = svg.getBoundingClientRect();
  return [...svg.querySelectorAll('text')].every(text => {
    const b = text.getBoundingClientRect();
    return b.left >= box.left-1 && b.top >= box.top-1 && b.right <= box.right+1 && b.bottom <= box.bottom+1;
  });
});
const evidence = [...main.querySelectorAll('details')].every(d =>
  d.matches('.sources') && d.querySelector('a[href]') && !d.querySelector('figure,h2,h3,table,article,section'));
window.scrollTo(0, 0);
const templateLayout = !__TEMPLATE__ || main.querySelectorAll('section[data-spkds]').length === 18;
document.body.dataset.layoutCheck = deepLink && leaf && collapsed && restored && chapterOpened && templateLayout && beside && gained && sidebar.open && width() === expanded && jump && hierarchy && visible && evidence && fits() ? 'pass' : 'fail';
</script>"""


def main():
    parser = argparse.ArgumentParser(description="Check the desktop report layout in headless Chromium.")
    parser.add_argument("--browser", required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.report:
        html = args.report.read_text(encoding="utf-8")
    else:
        template = TEMPLATE.read_text(encoding="utf-8")
        fields = dict.fromkeys(re.findall(r"\{\{(\w+)\}\}", template), "Report")
        sections = re.findall(r'<section[^>]* id="([^"]+)"', template)
        links = []
        for section in sections:
            children = '<ul><li><a href="#billing">Billing</a></li></ul>' if section == "module-design" else ""
            links.append(f'<li><a href="#{section}">{section}</a>{children}</li>')
        fields.update(language="en", chapter_links="<ul>" + "".join(links) + "</ul>",
                      content_styles="", module_design='<article id="billing" data-module="billing"><h3>Billing</h3>'
                                               '<figure><svg data-uml="state" viewBox="0 0 100 40">'
                                               '<text x="5" y="20">Paid</text></svg></figure></article>')
        html = re.sub(r"\{\{(\w+)\}\}", lambda m: fields[m[1]], template)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "report.html"
        path.write_text(html.replace("</body>", CHECK.replace("__TEMPLATE__", "false" if args.report else "true") + "</body>"), encoding="utf-8")
        for width in (1024, 1440):
            result = subprocess.run([
                args.browser, "--headless", "--disable-gpu", "--disable-background-networking",
                "--no-first-run", f"--user-data-dir={directory}/profile",
                f"--window-size={width},900", "--dump-dom", path.as_uri() + "#module-design",
            ], check=True, capture_output=True, text=True, timeout=30)
            if not re.search(r'<body\b[^>]* data-layout-check="pass"', result.stdout):
                parser.exit(1, f"Failed desktop index interaction at {width}px\n")
            print(f"Passed desktop index interaction at {width}px")


if __name__ == "__main__":
    main()
