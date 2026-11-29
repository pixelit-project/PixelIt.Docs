import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("webflasher", Path(__file__).parents[1] / "webflasher.py")
webflasher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(webflasher)


def release(tag, date="2026-10-31T12:00:00Z", prerelease=False, draft=False):
    return {
        "tag_name": tag, "published_at": date, "prerelease": prerelease, "draft": draft,
        "assets": [{"name": f"firmware_{tag}_ESP32_ulanzi{suffix}.bin"}
                   for suffix in ("", ".full-upgrade")],
    }


class WebflasherTests(unittest.TestCase):
    def test_release_selection_uses_publication_dates_across_pages(self):
        stable = release("v2.6.0")
        first = [release("v3.0.0-beta", "2024-01-01T00:00:00Z", True)] * 100
        beta = release("v2.7.0-beta.10", prerelease=True)
        second = [beta, release("v2.7.0-beta.9", "2026-10-30T00:00:00Z", True),
                  release("v9.0.0-beta", "2027-01-01T00:00:00Z", True, True),
                  release("v9.0.0-testing", "2027-01-01T00:00:00Z", True)]
        def fetch(url):
            return stable if url.endswith('/latest') else (first if url.endswith('page=1') else second)
        self.assertEqual(webflasher.latest_releases(fetch), (stable, beta))
        rc = release("v2.7.0-rc.0", "2026-11-01T00:00:00Z", True)
        second.append(rc)
        self.assertEqual(webflasher.latest_releases(fetch), (stable, rc))

    def test_stable_only_when_no_beta_exists(self):
        stable = release("v2.6.0")
        self.assertEqual(webflasher.latest_releases(lambda url: stable if url.endswith('/latest') else []),
                         (stable, None))

    def test_generation_keeps_latest_rc_and_removes_older_assets(self):
        stable = release("v2.6.0")
        rc = release("v2.7.0-rc.0", prerelease=True)
        old = release("v3.0.0-beta", prerelease=True)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'firmware').mkdir()
            for item in (stable, rc, old):
                for asset in item['assets']:
                    (root / 'firmware' / asset['name']).touch()
            (root / 'manifest').mkdir()
            (root / 'manifest' / 'manifest_orphan.json').write_text('{}')
            (root / 'manifest' / 'README.txt').write_text('keep')
            with patch.object(webflasher, 'ROOT', root), patch.object(webflasher, 'latest_releases', return_value=(stable, rc)):
                webflasher.main()
            entries = json.loads((root / 'meta.json').read_text())
            self.assertEqual([entry['version'] for entry in entries], ['v2.6.0'] * 2 + ['v2.7.0-rc.0'] * 2)
            self.assertTrue(all(entry['prerelease'] for entry in entries[2:]))
            self.assertEqual({entry['full-upgrade'] for entry in entries[:2]}, {False, True})
            self.assertEqual(len(list((root / 'manifest').glob('*.json'))), 4)
            self.assertEqual(len(list((root / 'firmware').glob('*.bin'))), 4)
            self.assertTrue((root / 'manifest' / 'README.txt').exists())
            for entry in entries:
                manifest = json.loads((root / 'manifest' / entry['manifest']).read_text())
                self.assertTrue((root / 'manifest' / manifest['builds'][0]['parts'][0]['path']).exists())

    def test_failed_release_validation_leaves_all_files_unchanged(self):
        stable = release("v2.6.0")
        beta = release("v2.7.0-beta", prerelease=True)
        for failure in ('api', 'stable_asset', 'beta_asset'):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / 'firmware').mkdir()
                (root / 'manifest').mkdir()
                assets = stable['assets'] + beta['assets']
                missing = {'stable_asset': assets[0]['name'], 'beta_asset': assets[-1]['name']}.get(failure)
                for asset in assets + release("v1.0.0")['assets']:
                    if asset['name'] != missing:
                        (root / 'firmware' / asset['name']).write_bytes(b'firmware')
                (root / 'manifest' / 'manifest_old.json').write_text('{}')
                (root / 'meta.json').write_text('[]')
                def snapshot():
                    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*') if p.is_file()}
                before = snapshot()
                with patch.object(webflasher, 'ROOT', root), patch.object(
                    webflasher, 'latest_releases', return_value=(stable, beta),
                    side_effect=OSError('API unavailable') if failure == 'api' else None,
                ):
                    with self.assertRaises((OSError, ValueError)):
                        webflasher.main()
                self.assertEqual(snapshot(), before)

    def test_ci_restores_missing_rc_assets_after_complete_download(self):
        stable = release("3.1.0")
        rc = release("3.2.0-rc.0", prerelease=True)
        image = b"\xe9firmware"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            firmware_dir = root / "firmware"
            firmware_dir.mkdir()
            for asset in stable["assets"]:
                (firmware_dir / asset["name"]).write_bytes(image)
            for asset in rc["assets"]:
                asset["size"] = len(image)
            with patch.object(webflasher, "ROOT", root), patch.object(
                webflasher, "latest_releases", return_value=(stable, rc),
            ), patch.object(webflasher, "urlopen") as download:
                download.side_effect = [io.BytesIO(image), io.BytesIO(image[:-1])]
                with self.assertRaisesRegex(ValueError, "Unexpected download size"):
                    webflasher.main(download_missing=True)
                self.assertEqual({path.name for path in firmware_dir.iterdir()},
                                 {asset["name"] for asset in stable["assets"]})
                self.assertFalse((root / "meta.json").exists())

                download.reset_mock()
                download.side_effect = [io.BytesIO(image) for asset in rc["assets"]]
                webflasher.main(download_missing=True)
                self.assertEqual([call.args[0] for call in download.call_args_list], [
                    "https://github.com/pixelit-project/PixelIt/releases/download/3.2.0-rc.0/" + asset["name"]
                    for asset in rc["assets"]
                ])
            for asset in rc["assets"]:
                self.assertEqual((firmware_dir / asset["name"]).read_bytes(), image)
            entries = json.loads((root / "meta.json").read_text())
            self.assertEqual({entry["version"] for entry in entries}, {"3.1.0", "3.2.0-rc.0"})

    def test_c3_release_keeps_ota_asset_and_flashes_only_full_image(self):
        stable = release("v2.6.0")
        beta = release("v2.7.0-beta", prerelease=True)
        for asset in beta["assets"]:
            asset["name"] = asset["name"].replace("ESP32_ulanzi", "ESP32C3_generic")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "firmware").mkdir()
            for asset in stable["assets"] + beta["assets"]:
                (root / "firmware" / asset["name"]).touch()
            with patch.object(webflasher, "ROOT", root), patch.object(
                webflasher, "latest_releases", return_value=(stable, beta),
            ):
                webflasher.main()
            entries = json.loads((root / "meta.json").read_text())
            entry, = [item for item in entries if item["beta"]]
            self.assertEqual(entry["chipFamily"], "ESP32-C3")
            self.assertTrue(entry["full-upgrade"])
            self.assertEqual(json.loads((root / "manifest" / entry["manifest"]).read_text())["builds"], [{
                "chipFamily": "ESP32-C3",
                "parts": [{"path": entry["path"], "offset": 0}],
            }])
            for asset in beta["assets"]:
                self.assertTrue((root / "firmware" / asset["name"]).exists())


    def test_missing_assets_fail_instead_of_offering_older_release(self):
        with self.assertRaises(ValueError):
            webflasher.select_firmware([], (release("v2.6.0"), None))

    def test_all_existing_filenames_remain_supported(self):
        for path in (webflasher.ROOT / 'firmware').glob('*.bin'):
            with self.subTest(filename=path.name):
                entry = webflasher.firmware_data(path.name)
                self.assertEqual(entry['manifest'], path.name.replace('firmware_', 'manifest_', 1).replace('.bin', '.json'))
                self.assertEqual(entry['full-upgrade'], path.name.endswith('.full-upgrade.bin'))


if __name__ == '__main__':
    unittest.main()
