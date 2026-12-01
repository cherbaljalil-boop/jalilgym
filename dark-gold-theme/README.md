# Dark Gold Teacher: a MagicOS theme for the Honor X9d

A classic theme in the spirit of an old library, fountain pens and fine watches. Near-black background, gold, serif type.
*Words open worlds.*

![preview](preview.png)

## What's inside

| Folder / file | Contents |
|---|---|
| `wallpapers/home_wallpaper.png` | Home screen, 1224×2700. Roman-numeral watch dial with IIII, leaf hands and "Mr. Djalil · English Teacher". Book, quill and tagline below. |
| `wallpapers/home_wallpaper_clock_frame.png` | The same home screen with an **empty** gold clock frame. Put a system analog clock widget inside it. |
| `wallpapers/lock_wallpaper.png` | Lock screen, 1224×2700. The top is left empty for the system clock. Gold "D" monogram ring and the lock tagline. |
| `icons/*.png` | 20 gold outline icons on black rounded squares, 192×192 |
| `aod/aod_clock.png` | Always-On Display image: a minimal gold clock on pure black (OLED friendly) |
| `hwt/DarkGoldTeacher.hwt` | Packaged Honor/Huawei theme |
| `live/live_clock.html` | A live analog clock that shows the real time. Works offline because the fonts are embedded. |
| `live/live_wallpaper.html` | The full home wallpaper, animated: live hands and twinkling gold dust |
| `live/live_wallpaper.mp4` | An 8-second seamless video loop for a MagicOS video wallpaper. It uses the frame version, so the clock widget shows the real time. |
| `svg/` | Vector source of every graphic |
| `src/build.py`, `src/extras.py` | Generators. Edit them and re-run to change anything. |
| `fonts/` | Cinzel, Playfair Display and Cormorant Garamond (SIL Open Font License) |

> **Note:** a static wallpaper can't run a clock. On the home wallpaper the hands are fixed at 10:08, the classic watch pose. For a working clock, use the frame wallpaper with the system clock widget, or the live HTML/MP4.

---

## Install on MagicOS (Honor X9d)

First copy the whole `dark-gold-theme` folder to the phone. You can use a USB cable, Google Drive or Honor Share. On the phone, put it in **Files → Internal storage → Download**.

### 1. Wallpapers (always works)
1. Open **Gallery**, then open `home_wallpaper.png` (or `home_wallpaper_clock_frame.png`).
2. Tap **⋮ More → Set as → Wallpaper**.
3. Choose **Home screen**. Pinch so the image fills the screen exactly; it is already sized for the X9d.
4. Repeat with `lock_wallpaper.png` and choose **Lock screen**.
5. Alternative route: **Settings → Home screen & wallpaper → Wallpaper → Gallery**.

> Turn off **Settings → Home screen & wallpaper → Wallpaper → Wallpaper zoom/scroll**, if your version has it, so the gold border stays put.

### 2. Clock widget inside the gold frame
1. Set `home_wallpaper_clock_frame.png` as the home wallpaper.
2. Pinch the home screen, then tap **Widgets → Clock** and choose the **analog** style.
3. Drag the widget into the centre of the frame. Long-press it to resize so the dial fills the ring.
4. Recommended: **Settings → Home screen & wallpaper → Home screen settings → Home screen layout → 4×6**. This keeps the dock clear of the book.

### 3. Always-On Display
1. Go to **Settings → Home screen & wallpaper → Always On Display** and turn it on.
2. Choose **Image / Artistic → Custom** (the name depends on the version). Pick `aod/aod_clock.png`, then crop it to the clock.
3. If your version only accepts its own clock styles, choose the simplest analog style. The image will still look right as an AOD photo.

### 4. Importing the theme file (.hwt)
**Method A: Themes app (try first)**
1. Copy `DarkGoldTeacher.hwt` to **Internal storage/Themes/**. Create the `Themes` folder if it doesn't exist; the name is case-sensitive.
2. Restart the phone, or force-stop **Themes** in Settings → Apps.
3. Open **Themes → Me → Themes**. "Dark Gold Teacher" should be listed. Tap **Apply**.
4. You can mix parts: **Themes → Me → Mix and match** lets you take only the icons, or only the lock screen.

**Method B: open the file directly**
Tap the `.hwt` in **Files**, then choose **Open with Themes**.

**If local import is blocked.** Recent MagicOS versions (8/9 and later) often hide or reject unsigned local themes. Fallbacks, from best to last resort:
1. **Wallpapers + widget.** Steps 1 and 2 above give about 90% of the look without any theme file.
2. **Icons through a launcher.** Install a launcher that supports custom icons (Nova Launcher, Lawnchair or Niagara). Long-press an app, choose **Edit**, then tap the icon and pick a PNG from `icons/`. Set the wallpapers in the launcher too.
3. **Shortcut icons on the stock launcher.** Use a shortcut maker such as *X Icon Changer* or *Shortcut Maker*. It creates a home-screen shortcut that opens each app with a gold icon. Hide the originals in a folder on the last page.
4. **Older import trick.** Changing the phone's region to China lets some older EMUI/MagicOS builds show "local themes". Many builds still block this, and it changes app-store behaviour. Not recommended.
5. **Official route.** Submit the theme to the Honor Themes designer programme. Signed themes always install.

### 5. Live / animated wallpaper
- **Video wallpaper.** Copy `live/live_wallpaper.mp4` to the phone. Open it in **Gallery**, then tap **⋮ → Set as → Wallpaper / Live wallpaper**. On some MagicOS builds the option is **Themes → Me → Wallpapers → Live → +**. Then add the analog clock widget inside the frame (step 2).
- If your build has no video wallpaper option, use a free app such as *Video Live Wallpaper*.
- **HTML version.** Open `live/live_clock.html` or `live/live_wallpaper.html` in Chrome. For a desk-clock mode while charging, tap **⋮ → Add to home screen** and open it fullscreen.

---

## About the .hwt format
A `.hwt` file is a ZIP archive that has been renamed. This package contains:

```
description.xml                    <HwTheme> metadata: title, author, designer, version, briefinfo
preview/cover.jpg                  thumbnail in the Themes app
preview/preview_unlock_0.jpg       lock-screen preview
preview/preview_launcher_0.jpg     home preview (+ _1 = widget-frame version)
preview/preview_icons_0.jpg        icon preview
wallpaper/home_wallpaper_0.jpg     home wallpaper
wallpaper/unlock_wallpaper_0.jpg   lock wallpaper
unlock                             ZIP (no extension) → wallpaper/unlock_wallpaper_0.jpg
icons                              ZIP (no extension) → <package.name>.png + icon_background/mask/border.png
```

Inside `icons`, each image is named after an app's package. Names for Honor (`com.hihonor.*`), Huawei (`com.huawei.*`/AOSP) and Google apps are all included, so the pack works whichever version of an app is installed. The Phone and Contacts icons use the EMUI convention: the dialer is `com.android.contacts.png` and contacts is `com.android.contacts.activities.PeopleActivity.png`. Honor has never published the full theme spec. This layout follows unpacked EMUI/MagicOS themes, so the Themes app may still refuse the file on newer firmware (see the fallbacks above).

To unpack it, rename the file to `.zip` and extract it. The inner `icons` and `unlock` files are also ZIPs.

## Rebuild / customise
```bash
pip install cairosvg pillow fonttools      # ffmpeg needed for the MP4
python3 dark-gold-theme/src/build.py       # SVG → PNG: wallpapers, icons, AOD
python3 dark-gold-theme/src/extras.py      # HTML clocks, .hwt, preview.png, MP4
```
Install the fonts in `fonts/` first (for example by copying them to `~/.fonts` and running `fc-cache -f`) so cairosvg renders the serif faces. The colours, taglines and the time shown on the static dial (`hands(h=10, m=8, s=48)`) are all at the top of `build.py`.
