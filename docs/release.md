# Release Checklist

1. Update `VERSION`.
2. Update `library.json` version.
3. Update `python/pyproject.toml` version.
4. Update `python/src/watchdog_client/client.py` `VERSION`.
5. Update `CHANGELOG.md`.
6. Add release notes under `docs/releases/`.
7. Run `py -3.13 tools/check_versions.py`.
8. Run Python tests from the repository root.
9. Run PlatformIO build from a consuming ESP32 project.
10. Commit, tag `vX.Y.Z`, and push.