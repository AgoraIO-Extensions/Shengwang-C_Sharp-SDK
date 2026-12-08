# Shengwang Unity RTM 2.3.1 dependency selection — EP-1235

## Published sources

Native URLs are copied from the [Native 2.3.1 QA report](https://confluence.agoralab.co/pages/viewpage.action?pageId=2057765332), which lists Shengwang and Agora distributions separately. Shengwang formal filenames are `RTM_*`, not `Shengwang_*`; their archive roots are `Shengwang_Native_SDK_for_*_MINI_RTM`. No URL was obtained by relabeling the Agora package.

The four Iris URLs are the existing Iris 2.3.1 Standalone/Unity set from IrisBuild #289, with Artifactory metadata under `CSDC_repo/EP/2.3.1/20261111`. Each downloaded ZIP's SHA equals the previously inspected official Iris archive used for the Agora 2.3.1 integration. Their shared download.agora.io route and Agora ABI names are retained intentionally; they do not mean the embedded Native may be reused as the Shengwang SDK.

Eight manifest keys reference seven unique ZIPs: the Apple Native ZIP supplies both iOS and macOS. All seven were downloaded with HTTP 200 and exact Content-Length and passed full ZIP CRC checks.

| Unique archive | Bytes | SHA-256 |
|---|---:|---|
| IRIS_ANDROID | 2350475 | `bbbb969bc4854df408ca86a13f0289d1f1609b2110dae367bd42c8fc319e0063` |
| NATIVE_ANDROID | 16816218 | `d8a6feca1c35f05a8d4b7902419134c7fa19e1dc06d9de79fa3bd129ffb6927c` |
| NATIVE_WIN | 10907147 | `4cf8e54d19d28404d25511bfb973254f9e2d5fcf05e2ba4a60c7490c1b7671c8` |
| IRIS_MAC | 8223380 | `19962edc3fc978d8935bcd1e7957b62471074ada3adc6a4cbe3b4e1151c7d00c` |
| IRIS_WIN | 1171326 | `7fdbd15e2779ea90c36218fef21dae36570741509b4cc9000e06b33722de5945` |
| NATIVE_APPLE | 27714441 | `7689d1dfa981fe20425098438c80ab942b3f49c1ed517420125492d07635d7f7` |
| IRIS_IOS | 934367 | `da90d2ecd70f4dfa0e2edc896e18db40f75acc24d672540b28b45b53cf7d218b` |

## Archive and ABI checks

- Native Android: ARMv7, ARM64, x86 and x86_64 runtime/JAR inputs present. ARM64 Native `libagora-rtm-sdk.so`, `libaosl.so` and standalone Iris wrapper have 16 KB PT_LOAD alignment. This does not prove a final Unity APK's 16 KB compatibility.
- Windows: Native x86/x64 DLLs and matching standalone Iris DLLs present; PE machines match. The three required Native imports per Iris DLL are exported by the selected Shengwang Native DLL.
- Apple: device iOS arm64/armv7 and macOS arm64/x86_64 Native slices present. Iris device framework and Mac Unity bundle include matching architectures. All three required Native symbols (`createAgoraRtmClient`, `getErrorReason`, `getVersion`) are present for each checked architecture.
- Native public-header bytes match the already adapted Agora 2.3.1 header set: Android 8/8, Windows 8/8, Apple 110/110 header entries including repeated platform slices. Native runtime binaries differ between distributions; no binary equivalence or cross-brand QA is claimed.
- The Mac Unity Iris bundle embeds an Agora Native framework. The RTM builder now clears existing frameworks correctly and installs the explicitly selected Shengwang Native. A check using the actual archives changed the embedded binary SHA from `de1412e8bff0e32dce250bdb7f677aadc274f81a1779698f61260f4f6676a0b2` to the selected Shengwang SHA `39d34a79b09c3315f425aec949def2dbe02a750003c0b323a0f64021b9062607`.
- The replaced Mac Unity bundle loaded successfully on the local host and reported Iris 2.3.1/build 321012. No SDK engine or network login was created; this is a local loader check, not Unity Editor/device QA.

## Boundaries

This is dependency selection and offline inspection only. No Native/Iris rebuild, Unity export, candidate publication, device login/message/reconnect QA or final CDN release was performed. Review the manifest and its parent implementation PR before building a candidate. The candidate must independently match these selected Native/Iris bytes and the intended Shengwang package branding.

