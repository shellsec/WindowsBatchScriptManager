import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import program_update


class UpdateRepositoryTests(unittest.TestCase):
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
