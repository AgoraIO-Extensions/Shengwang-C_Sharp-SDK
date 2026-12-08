import unittest

from rtm_dependencies import from_results, validate_url


class RtmDependenciesTest(unittest.TestCase):
    def inputs(self):
        return [{"platform": p, "product_type": "rtm",
                 "cdn": [f"https://download.shengwang.cn/sdk/release/Shengwang_Native_SDK_for_{p}_MINI_RTM_123.zip"],
                 "iris_cdn": [f"https://download.agora.io/sdk/release/iris_2.3.1-dev.4_RTM_{p}_Video_{'Unity' if p == 'Mac' else 'Standalone'}_123.zip"]}
                for p in ("Android", "iOS", "Mac", "Windows")]

    def test_complete_rtm_and_no_rtc_fallback(self):
        values = self.inputs()
        self.assertEqual(len(from_results(values)), 8)
        values[2]["iris_cdn"][0] = values[2]["iris_cdn"][0].replace("Unity", "Standalone")
        with self.assertRaises(ValueError):
            from_results(values)

    def test_reject_rtc_ambiguous_and_untrusted(self):
        for change in (lambda v: v[0].update(product_type="rtc"),
                       lambda v: v[0]["cdn"].append(v[0]["cdn"][0].replace("123", "456")),
                       lambda v: v[0]["cdn"].__setitem__(0, v[0]["cdn"][0] + "?token=private")):
            values = self.inputs()
            change(values)
            with self.assertRaises(ValueError):
                from_results(values)

    def test_published_native_zip_and_platform_identity(self):
        values = self.inputs()
        values[0]["cdn"][0] = "https://download.shengwang.cn/sdk/release/ShengwangRtmEngine_Android_Preview_2.3.1-dev.4_Video_20261022_034607.zip"
        self.assertEqual(len(from_results(values)), 8)
        values[0]["cdn"][0] = values[0]["cdn"][0].replace("download.shengwang.cn", "unapproved.invalid")
        with self.assertRaises(ValueError):
            from_results(values)
        values = self.inputs()
        values[0]["cdn"][0] = values[0]["cdn"][0].replace("_Android_", "_iOS_")
        with self.assertRaises(ValueError):
            from_results(values)

    def test_agora_release_cannot_be_relabelled_as_shengwang(self):
        values = self.inputs()
        native = {
            "Android": "Agora_RTM_JAVA_SDK_for_Android_v2.3.1.zip",
            "Windows": "Agora_RTM_C%2B%2B_SDK_for_Windows_v2.3.1.zip",
            "iOS": "Agora_RTM_OC_SDK_v2.3.1.zip",
            "Mac": "Agora_RTM_OC_SDK_v2.3.1.zip",
        }
        for item in values:
            item["cdn"] = ["https://download.agora.io/rtm2/release/" + native[item["platform"]]]
            item["iris_cdn"][0] = item["iris_cdn"][0].replace("2.3.1-dev.4", "2.3.1")
        with self.assertRaises(ValueError):
            from_results(values)
        # Changing only the hostname still does not change Native distribution identity.
        for item in values:
            item["cdn"][0] = item["cdn"][0].replace("download.agora.io", "download.shengwang.cn")
        with self.assertRaises(ValueError):
            from_results(values)

    def test_formal_shengwang_distribution_names_and_platforms(self):
        values = self.inputs()
        filenames = {
            'Android': 'RTM_JAVA_SDK_for_Android_v2.3.1.zip',
            'Windows': 'RTM_C%2B%2B_SDK_for_Windows_v2.3.1.zip',
            'iOS': 'RTM_OC_SDK_v2.3.1.zip',
            'Mac': 'RTM_OC_SDK_v2.3.1.zip',
        }
        for item in values:
            item['cdn'] = ['https://download.shengwang.cn/rtm2/release/' + filenames[item['platform']]]
            item['iris_cdn'][0] = item['iris_cdn'][0].replace('2.3.1-dev.4', '2.3.1')
        selected = from_results(values)
        self.assertEqual(selected['NATIVE_IOS_URL'], selected['NATIVE_MAC_URL'])
        self.assertEqual(len(selected), 8)
        for url, platform in [(selected['NATIVE_ANDROID_URL'], 'IOS'),
                              (selected['NATIVE_IOS_URL'], 'ANDROID'),
                              (selected['NATIVE_WIN_URL'] + '?token=private', 'WIN'),
                              (selected['NATIVE_WIN_URL'].replace('/rtm2/release/', '/unreviewed/'), 'WIN')]:
            with self.assertRaises(ValueError):
                validate_url(url, platform, False)


if __name__ == "__main__":
    unittest.main()
