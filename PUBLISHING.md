# Maintainer publication checklist

Drobo Insights is distributed through the Home Assistant Marketplace
(formerly HACS). The catalog and validation infrastructure retain
their HACS names.

1. Update documentation, changelog and manifest version.
2. Run protocol and Home Assistant integration tests.
3. Push changes and verify all GitHub Actions pass without ignores.
4. Publish a full GitHub release matching the manifest version.
5. Test installation through Marketplace using Add from link.
6. Submit a pull request to hacs/default, category integration.
7. Include links to the release and passing validation workflows.

Catalog approval is independent of release publication.

Reference:
https://contributors.home-assistant.io/marketplace/guides/catalog/
