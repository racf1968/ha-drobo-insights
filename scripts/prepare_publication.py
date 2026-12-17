"""Finalize repository metadata and licensing before the first public push."""
import argparse
import datetime
import json
import pathlib
import re
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("owner", help="GitHub account or organization that owns the repository")
parser.add_argument("--maintainer", required=True, help="GitHub username responsible for maintaining the integration")
parser.add_argument("--license", required=True, choices=["mit", "apache-2.0", "gpl-3.0"])
parser.add_argument("--copyright-holder", required=True)
args = parser.parse_args()
for value in (args.owner, args.maintainer):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]{0,38}", value):
        parser.error("Use a GitHub account name without @.")
root = pathlib.Path(__file__).resolve().parents[1]
url = f"https://github.com/{args.owner}/ha-drobo-insights"
license_body = subprocess.check_output(["gh", "api", f"licenses/{args.license}", "--jq", ".body"], text=True)
license_body = license_body.replace("[year]", str(datetime.date.today().year)).replace("[fullname]", args.copyright_holder).replace("[name of copyright owner]", args.copyright_holder)
(root / "LICENSE").write_text(license_body, encoding="utf-8")
p = root / "custom_components/drobo_insights/manifest.json"
m = json.loads(p.read_text())
m.update(documentation=url, issue_tracker=url + "/issues", codeowners=["@" + args.maintainer])
m = {"domain": m.pop("domain"), "name": m.pop("name"), **dict(sorted(m.items()))}
p.write_text(json.dumps(m, indent=2) + "\n")
print(f"Prepared {url}. Review LICENSE and manifest before committing.")
