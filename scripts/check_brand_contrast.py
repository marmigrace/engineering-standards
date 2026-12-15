"""Check the docs brand palette for readable text and link colours."""

import sys
from pathlib import Path


SCHEMES = {
    "light": {
        "background": "#F5F7F9",
        "text": "#14202B",
        "muted": "#5B6773",
        "primary": "#2B6A8F",
        "on_primary": "#FFFFFF",
        "accent": "#2B6A8F",
        "success": "#276E4F",
        "warm": "#C4512F",
    },
    "dark": {
        "background": "#0F1923",
        "text": "#E6EDF3",
        "muted": "#9FB0BF",
        "primary": "#6CB4DE",
        "on_primary": "#0F1923",
        "accent": "#6CB4DE",
        "success": "#5CC28F",
        "warm": "#F4A261",
    },
}


def relative_luminance(colour):
    rgb = [int(colour[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
        for value in rgb
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(foreground, background):
    first = relative_luminance(foreground)
    second = relative_luminance(background)
    return (max(first, second) + 0.05) / (min(first, second) + 0.05)


def main():
    failed = []
    css = (Path(__file__).resolve().parents[1] / "docs/stylesheets/brand.css").read_text(
        encoding="utf-8"
    )
    for scheme, colours in SCHEMES.items():
        for role, colour in colours.items():
            if role != "background" and colour.lower() not in css.lower():
                failed.append(f"{scheme} CSS {role}")

    for scheme, colours in SCHEMES.items():
        for role in ("text", "muted", "primary", "accent", "success"):
            ratio = contrast_ratio(colours[role], colours["background"])
            print(f"{scheme} {role}: {ratio:.2f}:1")
            if ratio < 4.5:
                failed.append(f"{scheme} {role}")
        # Header and tab text sit on the primary colour, not the page background.
        ratio = contrast_ratio(colours["on_primary"], colours["primary"])
        print(f"{scheme} header text: {ratio:.2f}:1")
        if ratio < 4.5:
            failed.append(f"{scheme} header text")
    if failed:
        print("FAILED: " + ", ".join(failed))
        return 1
    print("All brand text and link colours pass 4.5:1")
    return 0


if __name__ == "__main__":
    sys.exit(main())
