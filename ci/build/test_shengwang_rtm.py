"""Offline package-selection and pre-download guards; fixture URLs are not releases."""
import os
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SELECTOR = ROOT / 'ci/build/remove_code_by_macor.py'


class ShengwangRtmTest(unittest.TestCase):
    def test_unity_rtc_render_tools_are_excluded_only_without_rtc(self):
        for rtc in ['false', 'true']:
            with self.subTest(rtc=rtc), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                for part in ['Code/Rtc', 'Code/Rtm', 'Code/Tools', 'Resources', 'Unity/Editor']:
                    (root / part).mkdir(parents=True)
                for name in ['AgoraRenderTrackerMgr.cs', 'RenderTrackClock.cs', 'AgoraCallbackQueue.cs']:
                    source = ROOT / 'Agora-C_Sharp-RTC-SDK/Code/Tools' / name
                    shutil.copyfile(source, root / 'Code/Tools' / name)
                    (root / 'Code/Tools' / (name + '.meta')).write_text('guid: fixture')
                (root / 'Code/AgoraRtcSDK.asmdef').write_text('{"name":"AgoraRtcSDK"}')
                subprocess.run([sys.executable, str(SELECTOR), str(root), rtc,
                                'true', 'false', 'false', 'true', 'false', 'Shengwang'],
                               check=True, capture_output=True)
                for name in ['AgoraRenderTrackerMgr.cs', 'RenderTrackClock.cs']:
                    self.assertEqual((root / 'Code/Tools' / name).exists(), rtc == 'true', name)
                    self.assertEqual((root / 'Code/Tools' / (name + '.meta')).exists(), rtc == 'true', name)
                self.assertTrue((root / 'Code/Tools/AgoraCallbackQueue.cs').exists())
                self.assertTrue((root / 'Code/Rtm').exists())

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

    def test_mac_bundle_drops_embedded_native_before_copying_selected_native(self):
        script = (ROOT / 'ci/build/rtm-build.sh').read_text()
        start = script.index('    rm -rf "$MAC_DST_PATH/$bundle_name/Contents/Frameworks/')
        end = script.index('    delete_files "$MAC_DST_PATH"', start)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            frameworks = root / 'mac/Wrapper.bundle/Contents/Frameworks'
            previous = frameworks / 'Shared.framework'
            previous.mkdir(parents=True)
            (previous / 'stale').write_text('old embedded file')
            unused = frameworks / 'Old.framework'
            unused.mkdir()
            (unused / 'orphan').write_text('old embedded binary')
            selected = root / 'native/libs/Kit.xcframework/macos-arm64_x86_64/Shared.framework'
            selected.mkdir(parents=True)
            (selected / 'Native').write_text('selected Shengwang Native')
            subprocess.run(['bash', '-ec', script[start:end]], check=True,
                           env={**os.environ, 'MAC_DST_PATH': str(root / 'mac'),
                                'bundle_name': 'Wrapper.bundle', 'NATIVE_MAC_SRC_PATH': str(root / 'native')},
                           capture_output=True)
            self.assertFalse(unused.exists())
            self.assertFalse((previous / 'stale').exists())
            self.assertEqual((previous / 'Native').read_text(), 'selected Shengwang Native')


if __name__ == '__main__':
    unittest.main()
