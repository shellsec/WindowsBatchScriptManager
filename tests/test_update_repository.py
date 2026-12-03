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

    def test_before_rename_legacy_lookup(self):
        missing = HTTPError("", 404, "Not Found", {}, None)
        with patch.object(program_update, "_open", side_effect=[
            missing, self.metadata(program_update.LEGACY_REPO),
        ]) as open_url:
            release = program_update.check_release("1.3.41")
        self.assertIn(program_update.LEGACY_REPO, release.package_url)
        self.assertEqual([call.args[0] for call in open_url.call_args_list], [
            "https://api.github.com/repos/shellsec/WBSM/releases/latest",
            "https://api.github.com/repos/shellsec/WindowsBatchScriptManager/releases/latest",
        ])

    def test_after_rename_uses_new_repo_and_rejects_other_owner(self):
        with patch.object(program_update, "_open", return_value=self.metadata(program_update.REPO)):
            self.assertIn("shellsec/WBSM", program_update.check_release("1.3.41").package_url)
        with patch.object(program_update, "_open", return_value=self.metadata("shellsec/wbsm")):
            self.assertIn("shellsec/wbsm", program_update.check_release("1.3.41").package_url)
        with patch.object(program_update, "_open", return_value=self.metadata(program_update.REPO, "other/WBSM")):
            with self.assertRaisesRegex(ValueError, "missing the Windows ZIP"):
                program_update.check_release("1.3.41")
