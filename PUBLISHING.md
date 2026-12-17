# Maintainer publication checklist

This source bundle is staged for public release. The owner, maintainer and license must be set by the project owner before the first public push. No GitHub repository has been created by this bundle.

1. Log into GitHub CLI on your own workstation: `gh auth login`.
2. Run `gh auth status`. Use your actual username (or owning organization).
3. Run `python3 scripts/prepare_publication.py OWNER --maintainer USERNAME --license mit --copyright-holder "COPYRIGHT HOLDER"` after selecting the license (MIT, Apache 2.0 or GPL 3.0); review the resulting manifest and LICENSE.
4. Run `python3 -m unittest discover -s tests -v`.
5. Initialize Git with `git init -b main`, configure your preferred author and email, review `git add . && git diff --cached --stat`, then commit.
6. Create and push a public repository: `gh repo create OWNER/ha-drobo-insights --public --source=. --remote=origin --push --description "Read-only local Drobo NAS monitoring for Home Assistant"`.
7. Set repository topics: `gh repo edit OWNER/ha-drobo-insights --add-topic home-assistant --add-topic hacs --add-topic drobo --add-topic nas`.
8. Check the Actions tab until HACS validation, Hassfest, protocol tests and HA runtime integration tests all pass. Resolve any failures.
9. Create a formal release: `gh release create 0.1.0 --verify-tag --title "Drobo Insights 0.1.0" --notes-file CHANGELOG.md` after creating and pushing the corresponding tag: `git tag 0.1.0 && git push origin 0.1.0`.
10. Validate HACS installation using the custom repository (see README).
11. Submit a pull request to https://github.com/hacs/default adding the full owner/repository name to the integration list, according to current HACS submission rules. Only the owner or a major contributor should submit, and acceptance is not guaranteed.

References: https://www.hacs.dev/docs/publish/include/ and https://github.com/hacs/documentation/blob/main/source/docs/publish/include.md.
