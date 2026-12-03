import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import program_update


class UpdateRepositoryTests(unittest.TestCase):
    def test_rate_limit_uses_official_page_and_requires_checksum(self):
        limited = HTTPError("", 403, "Forbidden", {"X-RateLimit-Remaining": "0"}, None)
        page = io.BytesIO()
        page.geturl = lambda: "https://github.com/shellsec/wbsm/releases/tag/v1.3.43"
        stages = []
        with patch.object(program_update, "_open", side_effect=[limited, page]) as open_url:
            release = program_update.check_release("1.3.42", progress=lambda stage, _: stages.append(stage))
        self.assertEqual(open_url.call_args_list[1].args, ("https://github.com/shellsec/wbsm/releases/latest",))
        self.assertEqual(release.version, "1.3.43")
        self.assertEqual(release.package_digest, "")
        self.assertEqual(release.checksum_url, release.package_url + ".sha256")
        self.assertEqual(stages, ["checking", "checking_release_page"])

    def test_rate_limit_fallback_rejects_other_repo(self):
        limited = HTTPError("", 429, "Too Many Requests", {}, None)
        page = io.BytesIO()
        page.geturl = lambda: "https://github.com/other/wbsm/releases/tag/v1.3.43"
        with patch.object(program_update, "_open", side_effect=[limited, page]):
            with self.assertRaisesRegex(ValueError, "official latest release page"):
                program_update.check_release("1.3.42")

    def test_permission_error_is_not_treated_as_rate_limit(self):
        denied = HTTPError("", 403, "Forbidden", {}, None)
        with patch.object(program_update, "_open", side_effect=denied) as open_url:
            with self.assertRaises(HTTPError):
                program_update.check_release("1.3.42")
        open_url.assert_called_once()

    def metadata(self, repo, asset_repo=None):
        name = "WindowsBatchScriptManager-1.3.42-windows-x64.zip"
        return io.BytesIO(json.dumps({
            "tag_name": "v1.3.42",
            "assets": [{
                "name": name,
                "browser_download_url": f"https://github.com/{asset_repo or repo}/releases/download/v1.3.42/{name}",
                "digest": "sha256:" + "a" * 64,
            }],
        }).encode())

    def test_missing_release_queries_only_the_current_repository(self):
        missing = HTTPError("", 404, "Not Found", {}, None)
        with patch.object(program_update, "_open", side_effect=missing) as open_url:
            with self.assertRaises(HTTPError):
                program_update.check_release("1.3.41")
        open_url.assert_called_once_with("https://api.github.com/repos/shellsec/wbsm/releases/latest")

    def test_after_rename_uses_new_repo_and_rejects_other_owner(self):
        with patch.object(program_update, "_open", return_value=self.metadata(program_update.REPO)):
            self.assertIn("shellsec/wbsm", program_update.check_release("1.3.41").package_url)
        with patch.object(program_update, "_open", return_value=self.metadata("shellsec/WBSM")):
            self.assertIn("shellsec/WBSM", program_update.check_release("1.3.41").package_url)
        with patch.object(program_update, "_open", return_value=self.metadata(program_update.REPO, "other/WBSM")):
            with self.assertRaisesRegex(ValueError, "missing the Windows ZIP"):
                program_update.check_release("1.3.41")
