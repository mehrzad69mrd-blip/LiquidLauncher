from pathlib import Path
import re

GRADLE = Path("app/build.gradle.kts")
STRINGS = Path("app/src/main/res/values/strings.xml")
LOOKS = Path("app/src/main/java/dev/vulcanlauncher/model/Looks.kt")

def replace_once(path: Path, pattern: str, replacement: str):
    source = path.read_text(encoding="utf-8")
    updated, count = re.subn(pattern, replacement, source, count=1, flags=re.MULTILINE)
    if count != 1:
        raise SystemExit(f"Expected exactly one match in {path}: {pattern}")
    path.write_text(updated, encoding="utf-8")

replace_once(
    GRADLE,
    r'applicationId = "dev[.]vulcanlauncher"',
    'applicationId = "com.mehrzad.liquidlauncher.next"',
)
replace_once(
    GRADLE,
    r'versionName = "[^"]+"',
    'versionName = "0.1.0-liquid"',
)
replace_once(
    STRINGS,
    r'<string name="app_name" translatable="false">Vulcan</string>',
    '<string name="app_name" translatable="false">Liquid Launcher Next</string>',
)
# Fresh-install defaults: glass dock and horizontally paged app drawer.
replace_once(
    LOOKS,
    r'Choice\(\s*DOCK_GROUP,\s*"dockBg",\s*R[.]string[.]set_dockBg,\s*"none"',
    'Choice(DOCK_GROUP, "dockBg", R.string.set_dockBg, "glass"',
)
replace_once(
    LOOKS,
    r'Choice\(\s*DRAWER,\s*"drawerStyle",\s*R[.]string[.]set_drawerStyle,\s*"grid"',
    'Choice(DRAWER, "drawerStyle", R.string.set_drawerStyle, "pages"',
)

Path("LIQUID-BASE-NOTICE.md").write_text(
    "# Liquid Launcher Next — upstream notice\n\n"
    "This build is based on Vulcan Launcher by Krishnan Unnir, licensed under the MIT License.\n"
    "Upstream source: https://github.com/krishnanunnir/vulcan-launcher\n"
    "The upstream LICENSE file is retained. Liquid Launcher branding and changes are maintained separately.\n",
    encoding="utf-8",
)
print("Prepared Liquid Launcher Next identity, glass dock and paged app drawer.")
