import csv
import hashlib
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BATCH_DIR = ROOT / "tools" / "batches_4263658"
DATA_DIR = ROOT / "data"
GAME_DIR = Path(r"D:\SteamLibrary\steamapps\common\Aniimo")
STREAMING_LUA = GAME_DIR / "Aniimo_Data" / "StreamingAssets" / "cvs" / "res" / "lua"
CVS_LUA = GAME_DIR / "Aniimo_Data" / "cvs" / "res" / "lua"
XDF_PATH = STREAMING_LUA / "LuaScripts.xdf"
XDT_PATH = STREAMING_LUA / "LuaScripts.xdt"

EXPECTED_KEY_COUNT = 160678
TARGET_UPDATE = "4263658"
TARGET_REVISION = "9570c29e8b0926a7e4a9cf8365b2f413"
TARGET_XDT_SIZE = 3375450
TARGET_XDF_SHA256 = "ecb45b8cea8e7c37ed7ba8aa32ca6bb5d65e0207511c1f4d80e214f74ba6c178"

NEW_FONT_BUNDLES = [
    {
        "relative": "Aniimo_Data/StreamingAssets/cvs/res/uab/win/DefaultPackage/xpt21_ar_xgui_3f711bf8_ui_font_8d5437b3_ass_0_ffa3183b1126c1eb8bbc3907990f58f9.uab",
        "sha256": "2fe4f291138181ebc4731b7bd8e5d86e74b279c3c8796c0dbbab519fe7a743c8",
    },
    {
        "relative": "Aniimo_Data/StreamingAssets/cvs/res/uab/win/DefaultPackage/ar_xgui_xgui_font_8d5437b3_ass_0_f1178e7f8da223957c660b8cf59d654c.uab",
        "sha256": "775e942928c07b68daea89565bd47a9ccb018620327153b296aab32ca2c011d2",
    },
]

LEGACY_TAG_QUIRK_KEYS = {"1131176754", "1821624215", "1827691108"}


def load_official_en() -> dict[str, str]:
    with zipfile.ZipFile(XDF_PATH, "r") as zf:
        mapping = json.loads(zf.read("xfs/luascripts/Data/I18N/NewTextMap_en.json").decode("utf-8-sig"))
        bin_data = zf.read("xfs/luascripts/Data/I18N/Compress_en.bin")

    official_en = {}
    for k, v in mapping.items():
        if not str(k).startswith("_") and isinstance(v, list) and len(v) == 2:
            off, length = int(v[0]), int(v[1])
            text = bin_data[off : off + length].decode("utf-8", errors="replace")
            official_en[str(k)] = text

    print(f"[+] Loaded {len(official_en)} official English strings from build {TARGET_UPDATE}.")
    assert len(official_en) == EXPECTED_KEY_COUNT, f"Expected {EXPECTED_KEY_COUNT} keys, got {len(official_en)}"
    return official_en


def assemble_translations() -> dict[str, str]:
    out_trans_path = ROOT / "tools" / f"translations_{TARGET_UPDATE}.json"
    if not (BATCH_DIR / "output_batch_1.json").is_file() and out_trans_path.is_file():
        data = json.loads(out_trans_path.read_text(encoding="utf-8"))
        print(f"[+] Loaded {len(data)} translations from {out_trans_path.name}")
        return data

    batch_translations = {}
    for i in (1, 2):
        out_file = BATCH_DIR / f"output_batch_{i}.json"
        if not out_file.is_file():
            raise FileNotFoundError(f"Missing batch output: {out_file}")
        data = json.loads(out_file.read_text(encoding="utf-8"))
        for tid, trans in data.items():
            batch_translations[int(tid)] = trans

    unique_list = json.loads((ROOT / "tools" / "unique_4263658.json").read_text(encoding="utf-8"))
    updated_translations: dict[str, str] = {}
    for item in unique_list:
        tid = int(item["id"])
        if tid not in batch_translations:
            raise KeyError(f"Missing task ID {tid}")
        trans = batch_translations[tid]
        for k in item["keys"]:
            updated_translations[str(k)] = trans

    out_trans_path.write_text(json.dumps(updated_translations, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[+] Saved {len(updated_translations)} updated translations to {out_trans_path.name}.")
    return updated_translations


def validate_tags(en_text: str, it_text: str, key: str) -> list[str]:
    if key in LEGACY_TAG_QUIRK_KEYS:
        return []
    errors = []
    if not it_text.strip() and en_text.strip():
        errors.append(f"Empty translation for non-empty key {key}")
    for tag_name, pattern in [
        ("Style tags", r"<style=[^>]+>"),
        ("Link tags", r"<link=[^>]+>"),
        ("Color tags", r"<color=[^>]+>"),
        ("Sprite tags", r"<sprite=[^>]+>"),
        ("TimeAutoChange tags", r"<timeAutoChangeServer>"),
        ("customRichText", r"<customRichText\([^>]*\)>"),
        ("Numeric placeholder", r"\{[0-9]+\}"),
        ("Format specifier", r"%[0-9]*\.?[0-9]*[dfs]"),
        ("Inline color tag", r"#c[0-9a-fA-F]{6}"),
    ]:
        en_matches = sorted(re.findall(pattern, en_text))
        it_matches = sorted(re.findall(pattern, it_text))
        if en_matches != it_matches:
            errors.append(f"{tag_name} mismatch in key {key}: EN={en_matches} vs IT={it_matches}")

    clean_en = re.sub(r"#c[0-9a-fA-F]{6}.*?#z", "", en_text)
    clean_it = re.sub(r"#c[0-9a-fA-F]{6}.*?#z", "", it_text)
    en_tokens = sorted(re.findall(r"#[a-zA-Z0-9_]+#", clean_en))
    it_tokens = sorted(re.findall(r"#[a-zA-Z0-9_]+#", clean_it))
    if en_tokens != it_tokens:
        errors.append(f"Token placeholder mismatch in key {key}: EN={en_tokens} vs IT={it_tokens}")

    return errors


def main():
    print("=" * 60)
    print(f" Aniimo Update {TARGET_UPDATE} Translation Merger & QA")
    print("=" * 60)

    official_en = load_official_en()
    updated_translations = assemble_translations()

    csv_path = DATA_DIR / "translation_it.csv"
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        old_catalog = {row["key"]: row for row in csv.DictReader(f)}

    sorted_keys = sorted(official_en.keys(), key=lambda x: int(x) if x.isdigit() else 0)
    new_catalog = []
    missing_keys = []
    tag_errors = []

    for k in sorted_keys:
        en_text = official_en[k]
        sha = hashlib.sha256(en_text.encode("utf-8")).hexdigest()
        if k in updated_translations:
            it_text = updated_translations[k]
        elif k in old_catalog and sha == old_catalog[k]["source_sha256"]:
            it_text = old_catalog[k]["it"]
        else:
            missing_keys.append((k, en_text))
            continue

        errs = validate_tags(en_text, it_text, k)
        if errs:
            tag_errors.append((k, en_text, it_text, errs))

        new_catalog.append({"key": k, "source_sha256": sha, "it": it_text})

    if missing_keys:
        print(f"[-] ERROR: {len(missing_keys)} missing keys!")
        sys.exit(1)

    if tag_errors:
        print(f"[-] ERROR: {len(tag_errors)} keys with tag errors!")
        for k, en, it, errs in tag_errors[:10]:
            print(f"  [{k}] {errs}")
        sys.exit(1)

    print(f"[+] All {len(new_catalog)} keys verified with 0 tag errors and 0 missing!")

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["key", "source_sha256", "it"])
        writer.writeheader()
        writer.writerows(new_catalog)

    print(f"[+] Successfully wrote {len(new_catalog)} rows to data/translation_it.csv")

    CVS_LUA.mkdir(parents=True, exist_ok=True)
    shutil.copy2(XDF_PATH, CVS_LUA / "LuaScripts.xdf")
    shutil.copy2(XDT_PATH, CVS_LUA / "LuaScripts.xdt")

    cache_ver_line = f"1.0.{TARGET_UPDATE},{TARGET_XDT_SIZE},{TARGET_REVISION}\n"
    (STREAMING_LUA / "LuaCacheVer.txt").write_text(cache_ver_line, encoding="utf-8")
    (CVS_LUA / "LuaCacheVer.txt").write_text(cache_ver_line, encoding="utf-8")
    print(f"[+] Synced game files and updated LuaCacheVer.txt to: {cache_ver_line.strip()}")

    sys.path.insert(0, str(ROOT / "tools"))
    import aniimo_it_installer as installer

    key_manifest_sha = installer.sha256_keys(sorted_keys)
    content_manifest_sha = installer.sha256_keyed_text(official_en)

    sup_path = DATA_DIR / "supported_versions.json"
    sup_data = json.loads(sup_path.read_text(encoding="utf-8"))

    sup_data["translation_version"] = f"1.0.{TARGET_UPDATE}.0"
    sup_data["known_source_key_count"] = len(new_catalog)
    sup_data["known_source_key_sha256"] = key_manifest_sha
    sup_data["known_source_content_sha256"] = content_manifest_sha

    if TARGET_UPDATE not in sup_data["supported_game_updates"]:
        sup_data["supported_game_updates"].insert(0, TARGET_UPDATE)
    sup_data["latest_supported_game_update"] = TARGET_UPDATE

    if TARGET_REVISION not in sup_data["supported_game_revisions"]:
        sup_data["supported_game_revisions"].insert(0, TARGET_REVISION)

    sup_data["tested_game_update"] = TARGET_UPDATE
    sup_data["tested_game_revision"] = TARGET_REVISION
    sup_data["tested_archive_sha256"] = TARGET_XDF_SHA256
    sup_data["tested_date"] = "2026-12-29"
    sup_data["coverage"] = f"{len(new_catalog)}/{len(new_catalog)} catalog keys, 0 original fallbacks"

    existing_font_shas = {b["sha256"] for b in sup_data.get("native_font_bundles", [])}
    for fb in NEW_FONT_BUNDLES:
        if fb["sha256"] not in existing_font_shas:
            sup_data.setdefault("native_font_bundles", []).append(fb)

    sup_data["notes"] = [
        f"Steam client {TARGET_UPDATE} (2026-12-29). Proper names and technical tokens may remain unchanged."
    ]

    sup_path.write_text(json.dumps(sup_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[+] Updated data/supported_versions.json for {TARGET_UPDATE}.")


if __name__ == "__main__":
    main()
