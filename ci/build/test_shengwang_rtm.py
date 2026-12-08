"""Offline package-selection and pre-download guards; fixture URLs are not releases."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class ShengwangRtmTest(unittest.TestCase):
    def test_branded_ios_editor_path_and_rtm_assembly(self):
        for rtc, brand in [('false', 'Shengwang'), ('false', 'Agora'), ('true', 'Shengwang')]:
            with self.subTest(rtc=rtc, brand=brand), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                for part in ['Code/Rtc', 'Code/Rtm', 'Resources', 'Unity/Editor']:
                    (root / part).mkdir(parents=True)
                editor = root / 'Unity/Editor/post.cs'
                original = 'Agora-RTC-Plugin/Agora-Unity-RTC-SDK/Plugins/iOS'
                editor.write_text(original)
                (root / 'Code/AgoraRtcSDK.asmdef').write_text('{"name":"AgoraRtcSDK"}')
                subprocess.run([sys.executable, str(ROOT / 'ci/build/remove_code_by_macor.py'),
                                str(root), rtc, 'true', 'false', 'false', 'true', 'false', brand],
                               check=True, capture_output=True)
                if rtc == 'false':
                    self.assertEqual(editor.read_text(), f'{brand}-RTM-Plugin/{brand}-Unity-RTM-SDK/Plugins/iOS')
                    self.assertFalse((root / 'Code/Rtc').exists())
                    self.assertIn('AgoraRtmSDK', (root / 'Code/AgoraRtmSDK.asmdef').read_text())
                else:
                    self.assertEqual(editor.read_text(), original)
                    self.assertTrue((root / 'Code/AgoraRtcSDK.asmdef').exists())

    def test_build_stops_before_external_tools_without_reviewed_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'ci/build').mkdir(parents=True)
            for name in ['build_mac.sh', 'rtm-build.sh', 'rtm_dependencies.py']:
                (root / 'ci/build' / name).write_bytes((ROOT / 'ci/build' / name).read_bytes())
            result = subprocess.run(['bash', 'ci/build/build_mac.sh'], cwd=root,
                                    env={**os.environ, 'RTC': 'false', 'RTM': 'true', 'BRAND': 'Shengwang'},
                                    capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('No reviewed Shengwang RTM manifest', result.stderr)
            self.assertNotIn('start creating unity project', result.stdout)

    def test_agora_brand_is_rejected_before_dependency_resolution(self):
        result = subprocess.run(['bash', 'ci/build/rtm-build.sh'], cwd=ROOT,
                                env={**os.environ, 'RTC': 'false', 'RTM': 'true', 'BRAND': 'Agora'},
                                capture_output=True, text=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Shengwang RTM only', result.stdout)


if __name__ == '__main__':
    unittest.main()
