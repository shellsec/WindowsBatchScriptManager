import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from main import BatchManagerApp


class MaintenanceModeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = object.__new__(BatchManagerApp)
        self.app._maintenance_path = Path(directory.name) / "maintenance.json"
        self.app._maintenance_state = None
        self.app._maintenance_active = False
        self.app._maintenance_menu_index = 0
        self.app.root = Mock()
        self.app.status_var = Mock()
        self.app._settings_menu = Mock()
        self.app._task_text = lambda chinese, english: english
        self.app._init_task_features = Mock()
        self.app._refresh_remote_access_title = Mock()
        self.app._restore_restarted_tasks = Mock(return_value=False)
        self.app._should_start_minimized = Mock(return_value=False)
        self.app._update_executable = Mock(return_value=None)

    def test_armed_launch_persists_and_skips_startup_until_resumed(self):
        self.app._on_maintenance_action()
        self.assertEqual(self.app._read_maintenance_state(), "pending")
        self.assertFalse(self.app._maintenance_active)
        self.app._maintenance_state = self.app._read_maintenance_state()
        self.app._maintenance_active = True
        self.app.run()
        self.assertEqual(json.loads(self.app._maintenance_path.read_text()), {"state": "active"})
        callbacks = [call.args[1].__name__ for call in self.app.root.after.call_args_list]
        self.assertNotIn("_do_launch_on_start_items", callbacks)
        self.assertNotIn("_restart_on_start_items", callbacks)
        self.assertNotIn("_do_launch_api_on_start", callbacks)
        self.app._refresh_remote_access_title.assert_called_once_with(start_if_configured=False)
        self.assertEqual(self.app._read_maintenance_state(), "active")

        self.app._refresh_status = Mock()
        self.app._init_schedule_last_run = Mock()
        self.app._on_maintenance_action()
        self.app._init_schedule_last_run.assert_called_once()
        self.assertFalse(self.app._maintenance_active)
        self.assertIsNone(self.app._read_maintenance_state())
        self.assertEqual(len(self.app.root.after.call_args_list), len(callbacks))

    def test_cancel_pending_and_invalid_state_is_safe(self):
        self.app._on_maintenance_action()
        self.app._on_maintenance_action()
        self.assertIsNone(self.app._read_maintenance_state())
        self.app._maintenance_path.write_text("{")
        self.assertEqual(self.app._read_maintenance_state(), "active")

    def test_schedules_return_before_reading_items(self):
        self.app._maintenance_active = True
        self.app._schedule_paused = False
        self.app._refresh_paused = False
        self.app._write_schedule_debug = Mock()
        self.app._check_schedules()
        self.app._write_schedule_debug.assert_called_once()
