from pathlib import Path
R=Path(".")
def patch(path,old,new):
 p=R/path;s=p.read_text()
 if old not in s: raise SystemExit("Missing anchor: "+path)
 p.write_text(s.replace(old,new,1))
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''        fun from(o: JSONObject) = Item(
            o.getString("type"), o.getInt("page"), o.getInt("x"), o.getInt("y"), o.getInt("w"), o.getInt("h"),
            o.optString("app"), o.optInt("widgetId"), scale = o.optInt("scale", 100), name = o.optString("name"), nameColor = o.optInt("nameColor"),
            color = o.optInt("color", -1), icon = o.optString("icon")
        ).also { item ->
            val list = o.getJSONArray("apps")
            for (i in 0 until list.length()) item.apps.add(list.getString(i))
        }
''',
'''        fun from(o: JSONObject): Item? = runCatching {
            val type = o.optString("type")
            require(type in setOf("app", "folder", "widget"))
            Item(type, o.optInt("page", 0), o.optInt("x", 0), o.optInt("y", 0),
                o.optInt("w", 1).coerceAtLeast(1), o.optInt("h", 1).coerceAtLeast(1),
                o.optString("app"), o.optInt("widgetId"), scale = o.optInt("scale", 100).coerceIn(50, 150),
                name = o.optString("name"), nameColor = o.optInt("nameColor"),
                color = o.optInt("color", -1), icon = o.optString("icon")
            ).also { item ->
                val list = o.optJSONArray("apps")
                if (list != null) for (i in 0 until list.length()) {
                    val app = list.optString(i)
                    if (app.isNotBlank()) item.apps.add(app)
                }
                if (type == "app") require(item.app.isNotBlank())
                if (type == "widget") require(item.widgetId > 0)
                if (type == "folder") require(item.apps.isNotEmpty())
            }
        }.getOrNull()
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''    private val cols get() = prefs.getInt("cols", 4)
    private val rows get() = prefs.getInt("rows", 6)
''','''    private val cols get() = prefs.getInt("cols", 4).coerceIn(3, 6)
    private val rows get() = prefs.getInt("rows", 6).coerceIn(4, 8)
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''    private fun placeFrom(item: Item, start: Int, taken: List<Item>) {
        var p = start
''','''    private fun placeFrom(item: Item, start: Int, taken: List<Item>) {
        item.w = item.w.coerceIn(1, cols)
        item.h = item.h.coerceIn(1, rows)
        var p = start.coerceAtLeast(0)
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''    private fun load() {
        pages = prefs.getInt("pages", 2)
        val saved = prefs.getString("items", null)
        if (saved != null) {
            val list = JSONArray(saved)
            for (i in 0 until list.length()) items.add(Item.from(list.getJSONObject(i)))
            return
        }
''','''    private fun load() {
        pages = prefs.getInt("pages", 2).coerceIn(1, 40)
        val saved = prefs.getString("items", null)
        if (!saved.isNullOrBlank()) {
            val restored = runCatching {
                val list = JSONArray(saved)
                buildList {
                    for (i in 0 until list.length()) Item.from(list.optJSONObject(i) ?: continue)?.let(::add)
                }
            }.getOrElse { emptyList() }
            items.clear()
            items.addAll(restored)
            reflow()
            if (items.isNotEmpty()) return
            prefs.edit().remove("items").apply()
        }
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''    private fun save() {
        prefs.edit().putInt("pages", pages)
            .putString("items", JSONArray(items.map { it.json() }).toString()).apply()
    }
''','''    private fun save() {
        pages = pages.coerceIn(1, 40)
        runCatching {
            prefs.edit().putInt("pages", pages)
                .putString("items", JSONArray(items.map { it.json() }).toString()).apply()
        }
    }
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''    private fun wallpaper(width: Int, height: Int): Bitmap {
        val result = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
''','''    private fun wallpaper(width: Int, height: Int): Bitmap {
        val safeWidth = width.coerceIn(1, 4096)
        val safeHeight = height.coerceIn(1, 8192)
        val result = Bitmap.createBitmap(safeWidth, safeHeight, Bitmap.Config.ARGB_8888)
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''        var sample = 1
        while (bounds.outWidth / (sample * 2) >= width && bounds.outHeight / (sample * 2) >= height) sample *= 2
        val picture = if (file.exists())
            BitmapFactory.decodeFile(file.path, BitmapFactory.Options().apply { inSampleSize = sample }) else null
''','''        var sample = 1
        val targetW = (safeWidth * 2).coerceAtMost(4096)
        val targetH = (safeHeight * 2).coerceAtMost(4096)
        while (bounds.outWidth / (sample * 2) >= targetW || bounds.outHeight / (sample * 2) >= targetH) sample *= 2
        val picture = if (file.exists() && bounds.outWidth > 0 && bounds.outHeight > 0)
            BitmapFactory.decodeFile(file.path, BitmapFactory.Options().apply { inSampleSize = sample }) else null
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/WeatherWidget.kt",
'''            return WeatherData(v[0], v[1].toIntOrNull(), v[2].toIntOrNull(), v[3].toIntOrNull(),
                v[4], WeatherState.valueOf(v[5]), v[6].toBoolean())
''','''            return runCatching {
                WeatherData(v[0], v[1].toIntOrNull(), v[2].toIntOrNull(), v[3].toIntOrNull(),
                    v[4], WeatherState.valueOf(v[5]), v[6].toBooleanStrict())
            }.getOrNull()
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/WeatherWidget.kt",
'''            val scheduler = context.getSystemService(android.app.job.JobScheduler::class.java)
            fun job(id: Int) = android.app.job.JobInfo.Builder(id, ComponentName(context, RefreshJob::class.java))
''','''            val scheduler = context.getSystemService(android.app.job.JobScheduler::class.java) ?: return
            fun job(id: Int) = android.app.job.JobInfo.Builder(id, ComponentName(context, RefreshJob::class.java))
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/MainActivity.kt",
'''    private fun home() {
        val title = TextView(this).apply {
            text = "LIQUID GLASS WIDGETS"
            typeface = resources.getFont(R.font.anton)
            gravity = Gravity.CENTER
            maxLines = 1
            setAutoSizeTextTypeUniformWithConfiguration(14, 48, 1, android.util.TypedValue.COMPLEX_UNIT_SP)
            setTextColor(Color.WHITE)
            paint.shader = LinearGradient(0f, 0f, 0f, dp(56).toFloat(),
                0xFFC9CCD6.toInt(), 0xFF4658B0.toInt(), Shader.TileMode.CLAMP)
        }
        page.addView(title, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(60)))
        tile("Weather", 0xFF233076, 0xFF67709A) { show("weather") }
        tile("Clock", 0xFF7F8DC8, 0xFF8C839E) { show("clock") }
        tile("Calendar", 0xFF807F80, 0xFF9579EA) { show("calendar") }
        tile("Apps", 0xFFAD87F8, 0xFF895F68) { show("apps") }
        page.addView(View(this), LinearLayout.LayoutParams(1, 0, 1f))
        tile("Settings", 0xFFE09BA9, 0xFF7C3445) { show("settings") }
    }
''',
'''    private fun home() {
        page.setPadding(dp(22), dp(26), dp(22), dp(28))
        val eyebrow = TextView(this).apply {
            text = "LIQUID LAUNCHER NEXT"; textSize = 11f; letterSpacing = .18f
            typeface = resources.getFont(R.font.poppins_bold)
            setTextColor(0xFFB9C8FF.toInt()); gravity = Gravity.CENTER
        }
        page.addView(eyebrow, LinearLayout.LayoutParams(-1, dp(24)))
        val title = TextView(this).apply {
            text = "فضای خودت را بساز"; textSize = 27f
            typeface = resources.getFont(R.font.poppins_bold)
            setTextColor(Color.WHITE); gravity = Gravity.CENTER; setPadding(0, dp(4), 0, 0)
        }
        page.addView(title, LinearLayout.LayoutParams(-1, dp(48)))
        val subtitle = TextView(this).apply {
            text = "ویجت‌ها و ظاهر صفحه اصلی را شخصی‌سازی کن"; textSize = 12f
            setTextColor(0xFFD7D9E8.toInt()); gravity = Gravity.CENTER
        }
        page.addView(subtitle, LinearLayout.LayoutParams(-1, dp(30)))
        val grid = android.widget.GridLayout(this).apply { columnCount = 2; useDefaultMargins = false; setPadding(0, dp(18), 0, 0) }
        val entries = listOf(
            Triple("☁", "آب‌وهوا", { show("weather") }),
            Triple("◷", "ساعت", { show("clock") }),
            Triple("▦", "تقویم", { show("calendar") }),
            Triple("▣", "برنامه‌ها", { show("apps") })
        )
        entries.forEachIndexed { index, entry ->
            val card = TextView(this).apply {
                text = entry.first + "\\n\\n" + entry.second; textSize = 19f
                typeface = resources.getFont(R.font.poppins_bold); setTextColor(Color.WHITE)
                gravity = Gravity.CENTER; isClickable = true; isFocusable = true
                val palette = when(index) {
                    0 -> intArrayOf(0xFF263C78.toInt(), 0xFF536FA9.toInt())
                    1 -> intArrayOf(0xFF554A91.toInt(), 0xFF9274B8.toInt())
                    2 -> intArrayOf(0xFF315E70.toInt(), 0xFF5C9A9A.toInt())
                    else -> intArrayOf(0xFF79506F.toInt(), 0xFFB17B91.toInt())
                }
                background = RippleDrawable(android.content.res.ColorStateList.valueOf(0x44FFFFFF),
                    GradientDrawable(GradientDrawable.Orientation.TL_BR, palette).apply { cornerRadius = dp(22).toFloat() }, null)
                setOnClickListener { entry.third() }
            }
            val params = android.widget.GridLayout.LayoutParams().apply {
                width = 0; height = dp(142)
                columnSpec = android.widget.GridLayout.spec(index % 2, 1f)
                rowSpec = android.widget.GridLayout.spec(index / 2)
                setMargins(dp(5), dp(5), dp(5), dp(5))
            }
            grid.addView(card, params)
        }
        page.addView(grid, LinearLayout.LayoutParams(-1, dp(316)))
        val settingsCard = TextView(this).apply {
            text = "⚙     تنظیمات و شخصی‌سازی"; textSize = 15f
            typeface = resources.getFont(R.font.poppins_bold); gravity = Gravity.CENTER; setTextColor(Color.WHITE)
            background = RippleDrawable(android.content.res.ColorStateList.valueOf(0x44FFFFFF),
                GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT,
                    intArrayOf(0xFF57486E.toInt(), 0xFF754F68.toInt())).apply { cornerRadius = dp(18).toFloat() }, null)
            setOnClickListener { show("settings") }
        }
        page.addView(settingsCard, LinearLayout.LayoutParams(-1, dp(58)).apply { topMargin = dp(12) })
        val footer = TextView(this).apply {
            text = "Liquid Launcher  •  شخصی‌سازی بدون محدودیت"; textSize = 10f
            setTextColor(0xFFCFCDDA.toInt()); gravity = Gravity.CENTER; setPadding(0, dp(18), 0, 0)
        }
        page.addView(footer, LinearLayout.LayoutParams(-1, dp(38)))
    }
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''        load()
        page = prefs.getInt("homePage", 0)
        buildScreen()
''',
'''        load()
        pendingWidget = savedInstanceState?.getString("pendingWidget")?.let { raw ->
            runCatching { Item.from(JSONObject(raw)) }.getOrNull()
        }
        page = (savedInstanceState?.getInt("currentPage") ?: prefs.getInt("homePage", 0)).coerceAtLeast(0)
        buildScreen()
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''    override fun onStart() {
''',
'''    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        outState.putInt("currentPage", page)
        pendingWidget?.let { outState.putString("pendingWidget", it.json().toString()) }
    }

    override fun onStart() {
''')

# Icon sizing, optional labels and image caching.
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''    /** The chosen picture for an icon, or the app's own icon. */
    private fun itemIcon(item: Item): View {
        val file = java.io.File(item.icon)
        if (item.icon.isEmpty() || !file.exists()) return iconView(item.app)
        return ImageView(this).apply {
            setImageBitmap(BitmapFactory.decodeFile(file.path))
            scaleType = ImageView.ScaleType.CENTER_CROP
''',
'''    private val customIconCache = object : android.util.LruCache<String, Bitmap>(8 * 1024) {
        override fun sizeOf(key: String, value: Bitmap): Int = (value.byteCount / 1024).coerceAtLeast(1)
    }

    private fun customIcon(file: java.io.File): Bitmap? {
        customIconCache.get(file.path)?.let { return it }
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeFile(file.path, bounds)
        if (bounds.outWidth <= 0 || bounds.outHeight <= 0) return null
        var sample = 1
        while (bounds.outWidth / sample > 256 || bounds.outHeight / sample > 256) sample *= 2
        val bitmap = runCatching {
            BitmapFactory.decodeFile(file.path, BitmapFactory.Options().apply { inSampleSize = sample })
        }.getOrNull() ?: return null
        customIconCache.put(file.path, bitmap)
        return bitmap
    }

    /** The chosen picture for an icon, or the app's own icon. */
    private fun itemIcon(item: Item): View {
        val file = java.io.File(item.icon)
        if (item.icon.isEmpty() || !file.exists()) return iconView(item.app)
        val bitmap = customIcon(file) ?: return iconView(item.app)
        return ImageView(this).apply {
            setImageBitmap(bitmap)
            scaleType = ImageView.ScaleType.FIT_CENTER
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''            addView(itemIcon(item), FrameLayout.LayoutParams(size * 7 / 10, size * 7 / 10, Gravity.CENTER))
''',
'''            val iconSide = minOf((size * .88f).toInt(),
                maxOf((size * .72f).toInt(), setting("iconSize", 56) * item.scale / 100))
            addView(itemIcon(item), FrameLayout.LayoutParams(iconSide, iconSide, Gravity.CENTER))
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''        if (showName) box.addView(label(title(item), 12f).apply {
''',
'''        if (showName && prefs.getBoolean("showAppLabels", true)) box.addView(label(title(item), 12f).apply {
''')
patch("app/src/main/java/com/mehrzad/liquidlauncher/next/LauncherActivity.kt",
'''        slider("اندازه آیکون", "iconSize", 56, 36, 76)
        check("صفحه بعد با کشیدن به راست", "swipeRight")
''',
'''        slider("اندازه آیکون", "iconSize", 56, 36, 76)
        check("نمایش نام برنامه‌ها", "showAppLabels", true)
        check("صفحه بعد با کشیدن به راست", "swipeRight")
''')

manifest=R/"app/src/main/AndroidManifest.xml"
m=manifest.read_text()
m=m.replace('    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />\\n','',1)
m=m.replace('android:usesCleartextTraffic="false">','android:usesCleartextTraffic="false" android:allowBackup="false" android:supportsRtl="true">')
m=m.replace('android:screenOrientation="portrait" ','')
m=m.replace('<service android:name=".RefreshJob" android:permission="android.permission.BIND_JOB_SERVICE" />',
            '<service android:name=".RefreshJob" android:permission="android.permission.BIND_JOB_SERVICE" android:exported="true" />')
manifest.write_text(m)
print("Launcher hardening, wallpaper decoding limits, weather cache recovery, dashboard refresh and manifest cleanup applied.")
