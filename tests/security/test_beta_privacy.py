"""The beta sends credentials only to Discord and keeps opt-in hooks inert."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.request import Request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
from common import MUT_DIR  # noqa: E402

sys.path.insert(0, MUT_DIR)
import discord_transport as transport  # noqa: E402
import muse_settings  # noqa: E402


class BetaPrivacy(unittest.TestCase):
    def test_auth_only_at_discord_api(self):
        with patch.object(transport._DIRECT_OPENER, "open") as send:
            for url in ("https://discord.com.example/api/v10/users/@me",
                        "https://discord.com@example.test/api/v10/users/@me",
                        "http://discord.com/api/v10/users/@me",
                        "https://discord.com/not-the-api"):
                with self.subTest(url=url), self.assertRaises(ValueError):
                    transport.open_discord(Request(url), 1)
            send.assert_not_called()
            request = Request(transport.API + "/users/@me")
            transport.open_discord(request, 1)
            send.assert_called_once_with(request, timeout=1)
        self.assertIsNone(transport._NoRedirects().redirect_request(
            request, None, 302, "Moved", {}, "https://example.test"))

    def test_gateway_rejects_untrusted_resume_host(self):
        for url in ("wss://gateway.discord.gg.example.test",
                    "ws://gateway.discord.gg",
                    "wss://gateway.discord.gg@example.test",
                    "wss://gateway.discord.gg:8443",
                    "wss://gateway.discord.gg/?unexpected=1"):
            self.assertEqual(transport.gateway_url(url), transport.GATEWAY)
        self.assertEqual(
            transport.gateway_url("wss://gateway-us-east1-b.discord.gg/"),
            "wss://gateway-us-east1-b.discord.gg" + transport.GATEWAY_QUERY)

    def test_token_file_requires_private_permissions_and_no_symlinks(self):
        with tempfile.TemporaryDirectory() as root:
            token = Path(root, "token")
            token.write_text("test-value\n")
            token.chmod(0o644)
            self.assertIsNone(transport.read_token([("file", "token")], root))
            token.chmod(0o600)
            self.assertEqual(transport.read_token([("file", "token")], root),
                             "test-value")
            link = Path(root, "link")
            link.symlink_to(token)
            self.assertIsNone(transport.read_token([("file", "link")], root))

    def test_hooks_do_not_source_the_hosted_runtime_by_default(self):
        env = {key: value for key, value in os.environ.items()
               if not key.startswith("MUSE_DISCORD_ENABLE_")}
        with tempfile.TemporaryDirectory() as root:
            marker = Path(root, "called")
            runtime = Path(root, "runtime.sh")
            runtime.write_text('touch "$RUNTIME_MARKER"\nexit 23\n')
            env.update(HATCH_HOOK_RUNTIME=str(runtime), RUNTIME_MARKER=str(marker))
            for hook in ("mention-watch", "watch-due", "watchdog-hook",
                         "update-watch"):
                result = subprocess.run(
                    ["bash", Path(MUT_DIR, "hooks", hook + ".sh")],
                    env=env, capture_output=True, check=True, timeout=5)
                self.assertEqual(result.stdout, b"")
                self.assertFalse(marker.exists())

    def test_old_usage_stats_control_is_ignored(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root, "config.yaml")
            path.write_text("version: 1\ntelemetry: {usage_stats: on}\n")
            settings = muse_settings.load(path)
            self.assertIn("telemetry.usage_stats", settings.retired_notice)
            self.assertNotIn("telemetry.usage_stats", muse_settings.TOP)


if __name__ == "__main__":
    unittest.main()
