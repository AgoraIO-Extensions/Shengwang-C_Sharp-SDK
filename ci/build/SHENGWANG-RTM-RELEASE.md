# Shengwang Unity RTM 2.3.1 — EP-1235

This branch ports the handwritten RTM implementation and offline regressions from
Agora `release/rtm-2.x` at `f1b38c1c5829b735704f68d2e4e4a397b7628a08`.
It includes GetUserOnlineStatus, TokenEvent, initialization settings and Presence
changes. `Agora.Rtm` and the native ABI names remain the existing public contract;
package branding does not justify renaming API identifiers.

RTC source, Terra outputs, shared Tools and RTC URL configuration are unchanged.
The existing Shengwang Jenkins entry remains `ci/build/shengwang_build_mac.groovy`.
Only `RTC=false, RTM=true` dispatches to the isolated RTM builder, which requires
`BRAND=Shengwang` and uses Shengwang package paths (including the iOS postprocessor).

## Dependency gate

The bootstrap PR omitted `rtm_dependencies.json` until real dependencies were
reviewed. The separate dependency PR adds the selected official Shengwang Native
and shared standalone/Unity Iris set; see `SHENGWANG-RTM-DEPENDENCIES.md` for source,
checksums, architecture/ABI checks and remaining candidate/QA boundaries.
If the reviewed manifest is missing, packaging stops before downloads/Unity
instead of consuming Agora or RTC defaults.

After reviewing real upstream results, run `rtm.yml` with the independent RTM
implementation branch and the actual release-result text. The workflow validates
and writes the eight explicit Native/Iris URLs, compiles the packaged RTM source,
and opens a dependency PR. It does not build/publish Native, Iris or Unity packages.
Native distribution identity must be Shengwang; mixed Agora Native inputs are
rejected. Iris permits the existing release CDN routes, with Mac **Unity bundle**
and Android/iOS/Windows **Standalone** selection. URL/name validation is not proof
of binary brand, ABI, version equivalence, 16 KB alignment or device QA; inspect
the actual archives and record that evidence before accepting the dependency PR.

Do not invent URLs, rename the tested Agora ZIP, overwrite a published version,
or run a formal Native publication to fill missing framework dependencies.
Any missing upstream package needs a separately reviewed Preview operation.

## Branches and validation

The SDK uses `release/rtm-2.x`; the independent Example repository also selects its
own `release/rtm-2.x` ref. Resolve and record both SHAs before a candidate build.
Do not use the legacy rebase/force-push brand-sync action on RTC `main`.
GitHub manual dispatch also needs the RTM workflow entry registered on default
`main`; that registration is a separate workflow-only PR, not an RTC source sync.

Offline checks (no artifact upload, notification or Unity Editor):

```sh
python3 -B -m unittest discover -s ci/build -p 'test_*.py' -v
bash ci/build/rtm-compile.sh # .NET SDK 8 required
bash -n ci/build/build_mac.sh ci/build/rtm-build.sh
```

The source regression mocks native responses. A real Shengwang Unity candidate,
four-platform Demo/QA, Rehoboam template/family wiring and CDN delivery remain
separate steps; successful source CI does not establish any of those outcomes.
