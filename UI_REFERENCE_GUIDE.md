# UI Implementation Reference

A reference document for replicating UI patterns, architecture, and visual language in another Android/Compose project.

---

## 1. Architecture Overview

### Tech Stack
- **Language:** Kotlin
- **UI Framework:** Jetpack Compose (declarative)
- **Dependency Injection:** Koin (migrated from Hilt)
- **Media:** Media3 (ExoPlayer)
- **Navigation:** Jetpack Navigation Compose
- **State Management:** ViewModel + StateFlow + Compose state
- **Persistence:** Room (database), DataStore (preferences)

### Module Structure

| Module | Purpose |
|---|---|
| `app/` | Screens, ViewModels, navigation, playback service, settings |
| `core/design-system/` | Shared KMP design tokens (colors, type, spacing, glass, motion) |
| `hig/` | Cupertino-style controls, theme primitives, accessibility helpers, glass utilities |
| `innertube/` | YouTube Music / InnerTube API client |
| `lyrics/` | Lyrics providers, parsing, display |
| `canvas/` | Animated canvas and catalog |
| `artwork/` | Artwork loading, caching, presentation |
| `integrations/` | Discord, music recognition, etc. |
| `network-storage/` | SMB and WebDAV |

**Key principle:** Design tokens live in `core/design-system/` (Kotlin Multiplatform), platform-specific theming lives in the app module's `ui/theme/` and `ui/ios/foundation/` packages.

---

## 2. Design Language: "Liquid Glass" + Cupertino

  visual identity combines Apple's Human Interface Guidelines (Cupertino style) with a custom "Liquid Glass" effect system. **Material Design components are explicitly avoided** for UI controls — only Material3 infrastructure (ColorScheme bridging, shapes) is used under the hood.

### Core Visual Principles
1. **Frosted glass surfaces** that blur and refract the content behind them
2. **Artwork-driven theming** — the UI recolors itself to match album art
3. **iOS-style controls** (Cupertino menus, sheets, settings groups, squircle shapes)
4. **Spring-based motion** modeled on SwiftUI's animation system
5. **Adaptive contrast** — text colors auto-adjust based on background luminance

---

## 3. Theme System

### Layer 1: Design Tokens (`core/design-system/`)

A platform-agnostic ` DesignTokens` object is the single source of truth:

```kotlin
object  DesignTokens {
    object Colors {
        val AccentRed = Color(0xFFFA2D48)
        val Background = Color(0xFF121212)
        val BackgroundElevated = Color(0xFF1A1A1A)
        val Card = Color(0xFF1C1C1E)
        val CardSecondary = Color(0xFF2C2C2E)
    }
    object Metrics {
        val ContentGutter = 20.dp      // Horizontal screen padding
        val ItemGap = 16.dp            // Gap between siblings
        val SectionGap = 24.dp         // Gap between sections
        val TextGap = 2.dp             // Gap between stacked text lines
        val ArtworkCorner = 8.dp       // Artwork corner radius
        val CardCorner = 14.dp         // Card corner radius
        val LargeCardCorner = 18.dp    // Large card corner radius
    }
    object Type {
        val ScreenTitle = 34.sp            // "Listen Now"
        val SectionHeader = 22.sp          // "Recently Played"
        val ItemTitle = 15.sp              // Tile/row primary text
        val ItemSubtitle = 13.sp           // Tile subtitle, metadata
        val Caption = 12.sp               // Captions
        // Each size has a pinned lineHeight (not derived)
    }
    object Glass {
        const val MaxLensDp = 48f
        const val MiniPlayerBlurDp = 3f
        const val MiniPlayerSaturation = 2f
        const val MiniPlayerLensHeight = 0.6f
        const val MiniPlayerLensAmount = 0.69f
    }
}
```

### Layer 2: Apple Tokens (`ui/theme/AppleTokens.kt`)

Wraps design tokens with Apple-specific semantics and contrast helpers:

```kotlin
object AppleTokens {
    val AccentRed =  DesignTokens.Colors.AccentRed
    val Bg =  DesignTokens.Colors.Background           // Dark grey, not pure black
    val BgElevated =  DesignTokens.Colors.BackgroundElevated
    val Card =  DesignTokens.Colors.Card
    
    // Adaptive contrast: derives text color from background
    fun onColor(bg: Color): Color       // Primary text — pushes to readable extreme
    fun onColorSecondary(bg: Color): Color  // Subtitles, counts — tinted but legible
    fun onColorHeading(bg: Color): Color    // Headings — most tint, still readable
    
    // Motion constants modeled on SwiftUI
    object Motion {
        const val Stiffness = 158f  // (2*pi / 0.5s)^2
        fun <T> standard()   // SwiftUI .smooth — the default
        fun <T> emphasis()   // SwiftUI .snappy / bounce: 0.15
        fun <T> expressive() // bounce: 0.24 — hero transitions only
        fun <T> fade()       // 200ms tween — crossfades
    }
}
```

### Layer 3: iOS Color System (`ui/ios/foundation/`)

A full iOS-style semantic color palette:

```kotlin
// IosColors holds ~40 semantic color slots:
// - systemBackground, secondarySystemBackground, tertiarySystemBackground
// - systemGroupedBackground, secondarySystemGroupedBackground, ...
// - label, secondaryLabel, tertiaryLabel, quaternaryLabel
// - separator, opaqueSeparator
// - accent (user-configurable)
// - systemRed, systemBlue, systemGreen, ...

// IosDesignSystem provides role extensions:
object IosDesignSystem {
    val IosColors.canvas: Color          // Screen background
    val IosColors.card: Color            // Card on canvas
    val IosColors.primaryText: Color     // Primary content
    val IosColors.secondaryText: Color   // Metadata, subtitles
    val IosColors.hairline: Color        // Dividers
}
```

### Layer 4:   Theme Composable

The root theme wraps everything:

```kotlin
@Composable
fun  Theme(
    darkTheme: Boolean,
    pureBlack: Boolean,     // OLED mode
    themeColor: Color,      // User accent
    signature: SignatureTheme?, // Special themes (Doomsday, Fruitcake)
    content: @Composable () -> Unit,
) {
    // Provides: LocalAccentColor, LocalAccentTextColor, LocalOHaptics
    // Wraps: IosTheme -> MaterialTheme (bridge only)
}
```

**CompositionLocal providers used throughout:**

| Local | Purpose |
|---|---|
| `LocalAccentColor` | User's chosen accent (nav bar only) |
| `LocalAccentTextColor` | Readable accent for text |
| `LocalGlassEffectConfig` | Glass blur, lens, tint, style settings |
| `LocalAppBackdrop` | The captured backdrop glass surfaces sample |
| `LocalAmbientBackgroundColor` | Current artwork-driven background |
| `LocalSampledChromeDark` | Whether chrome should use dark appearance |
| `LocalSignature` | Active signature theme |
| `LocalStudioUi` | Whether Apple Music style is active |

---

## 4. Glass Effect System

The glass system is the most distinctive visual feature. It has three rendering styles:

### Glass Styles
```kotlin
enum class GlassStyle {
    LIQUID,       // Blur + saturation + lens refraction + specular rim
    BLUR,         // Blur and saturation without lens or rim
    TRANSPARENT,  // Translucent tint, no backdrop capture
}
```

### How It Works

1. **Backdrop Capture:** The app captures its full content into a `Backdrop` layer (`LocalAppBackdrop`)
2. **Effects Pipeline:** Each glass surface applies: saturation boost -> blur -> lens refraction
3. **Surface Tint:** A semi-transparent tint is painted over the processed backdrop
4. **Specular Rim:** An edge highlight ("pluck") with configurable color, angle, and falloff
5. **Shadow:** Soft drop shadow under the glass

### Using Glass (`Modifier.liquidGlass`)

```kotlin
Modifier.liquidGlass(
    config = glassConfig,
    shape = ContinuousRoundedRectangle(percent = 50),
    highlightAlpha = 0.55f,
    rimTintColor = Color.Unspecified,  // Adapts to artwork
    outerShadow = true,
    role = GlassRole.Header,
)
```

### Glass Tokens (`GlassTintTokens`)

Detailed per-theme values for every glass surface property:

```kotlin
object GlassTintTokens {
    // Base surface
    val SurfaceBaseDark = Color(0xFF171717)
    val SurfaceBaseLight = Color(0xFFF5F5F7)
    const val BaseSurfaceOpacityDark = 0.15f   // White lift, not smoke
    const val BaseSurfaceOpacityLight = 0.40f
    
    // Specular rim
    const val PluckAlphaNeutralDark = 0.30f
    const val PluckAlphaHeroDark = 0.48f       // Brighter on artwork
    
    // Content colors on glass
    val IconOpaqueBlackishLight = Color(0xFF111111)
    const val IconDimOpacity = 0.85f            // Dark mode icons
    const val TitleDimOpacity = 0.92f           // Dark mode titles
}
```

### Fallback for Unsupported Devices

Glass requires API 31+ (Android 12) and RenderEffect. On older devices:
- Falls back to a translucent background fill with the same tint color
- `isGlassSupported()` and `isGlassAllowed()` gate the feature

---

## 5. Shapes: Continuous Rounded Rectangles (Squircles)

All corners use iOS-style continuous curvature, not standard rounded rects:

```kotlin
// Custom shape that draws squircle curves
class ContinuousRoundedRectangle(cornerRadius: Dp)
class ContinuousRoundedRectangle(percent: Int)  // Capsule at 50

// The M3 shape scale is overridden:
val AppShapes = Shapes(
    extraSmall = ContinuousRoundedRectangle(4.dp),
    small = ContinuousRoundedRectangle(8.dp),    // Artwork
    medium = ContinuousRoundedRectangle(8.dp),    // Controls
    large = ContinuousRoundedRectangle(14.dp),    // Cards
    extraLarge = ContinuousRoundedRectangle(18.dp),
)
```

---

## 6. Motion System

All animation specs are defined centrally in `MotionTokens` and accessed through `Motion`:

### Spring-Based (Interruptible)

```kotlin
// Standard: SwiftUI .smooth — most transitions
spring(dampingRatio = 1.0f, stiffness = 158f)

// Emphasis: SwiftUI .snappy — selection, toggles
spring(dampingRatio = 0.85f, stiffness = 158f)

// Expressive: hero transitions only (slight bounce)
spring(dampingRatio = 0.76f, stiffness = 158f)

// Selection puck movement
spring(dampingRatio = 0.76f, stiffness = 750f)

// Press feedback (scale down/up)
spring(dampingRatio = 0.75f, stiffness = 1220f)
```

### Tween-Based (For Fades and Morphs)

```kotlin
// Cross-fades
tween(200ms)

// Player morph open: 340ms, iOS nav curve
tween(340ms, easing = CubicBezierEasing(0.3f, 0.5f, 0.4f, 1f))

// Player morph close: 260ms, same curve
tween(260ms, easing = CubicBezierEasing(0.3f, 0.5f, 0.4f, 1f))

// Artwork transitions: custom exponential decay
tween(350ms, easing = artworkEasing)

// Navigation push: parallax at 30%
tween(260ms, easing = CubicBezierEasing(0.32f, 0.72f, 0f, 1f))
```

### Micro-Interactions

- **Bounce click:** Scale down to 0.84 on press, spring back to 1.0 (see `bounceClick` modifier)
- **Tab glyph bounce:** Dip on selection/fold, spring back with damping 0.42, stiffness 420
- **Glass theme fade:** 280ms color crossfade when switching light/dark

---

## 7. Navigation

### Bottom Navigation: Folding Tab Bar

The nav bar is a custom `FoldingTabBar` (not Material's `BottomNavigation`):

- **Expanded:** Shows icon + label rows with a glass puck selection indicator
- **Folded (inline):** Collapses to a compact bar on scroll
- **Glass surface:** The bar itself is a `liquidGlass` surface sampling the app backdrop
- **Search mode:** The search tab expands into a search input pill within the bar
- **Dock styles:** Supports both "Folding" and "Classic" dock styles

### Navigation Graph

Uses Jetpack Navigation Compose with `NavHostController`:

```kotlin
// Screens defined as sealed class
sealed class Screens(titleId: Int, route: String, icon: Int) {
    object Home : Screens(...)
    object Search : Screens(...)
    object Library : Screens(...)
    object Explore : Screens(...)
    // etc.
}

// Tab selection persists across detail routes ("sticky selection")
val selectedTabKey = rememberStickySelectedRoute(currentRoute, tabScreens)
```

### Screen Structure Pattern

```kotlin
@Composable
fun SomeScreen(navController: NavController, viewModel: SomeViewModel = koinViewModel()) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    
    // Pull-to-refresh wrapper
    PullToRefreshBox(isRefreshing, onRefresh) {
        LazyColumn(
            contentPadding = PaddingValues(horizontal = AppleTokens.Gutter),
            verticalArrangement = Arrangement.spacedBy(AppleTokens.SectionGap),
        ) {
            // Screen title
            item { NavigationTitle("Screen Title") }
            
            // Content sections
            items(data) { item ->
                // List rows or grid items
            }
        }
    }
}
```

---

## 8. Artwork Color Extraction

The app extracts colors from album artwork to tint hero screens:

### Color Engine Pipeline
1. **Bitmap analysis** via `ColorEngine.analyze(bitmap, cacheKey)`
2. **Achromatic detection** — greyscale artwork gets desaturated gradients, not blue fallback
3. **Score-based selection** — uses Google's `Score.score()` for perceptual ordering
4. **Result caching** — keyed by artwork URL to avoid re-extraction

### HeroPalette

```kotlin
data class HeroPalette(
    val background: Color,     // Dominant/most vivid swatch
    val accent: Color,         // Second distinct swatch
    val wash: Color,           // Bottom-edge mean (continuation effect)
    val primaryText: Color,    // WCAG-enforced, hue-preserving
    val secondaryText: Color,  // Tinted metadata color
)
```

### Adaptive Text Color

Text on artwork-tinted backgrounds preserves the artwork's hue rather than using flat white/black:

```kotlin
// Push background hue to readable extreme, with:
// - Saturation cap (body text: 0.16, secondary: 0.42, headings: 0.55)
// - Lightness target that maintains 4.5:1 WCAG contrast
// - Walk-to-extreme loop if initial target doesn't pass
fun onColor(bg: Color): Color = bg.shiftedForContrast(
    saturation = 0.16f, 
    lightness = 0.96f to 0.10f  // (on-dark, on-light)
)
```

---

## 9. Component Patterns

### iOS Settings Groups

```kotlin
IosSettingsGroup(
    title = "Section Header",  // Sentence case, not caps
    items = listOf(
        IosSettingsItem(title = "Option", trailing = { IosChevron() }, onClick = {}),
        IosSettingsItem(title = "Toggle", trailing = { IosSwitch(checked) }),
    ),
)
```

### Bottom Sheets

iOS-style page sheets with glass material:

```kotlin
CupertinoModalBottomSheet(...)   // Full modal sheet
IosPageSheet(...)                // Page-style sheet
BottomSheetMenu(...)             // Action sheet with glass backdrop
```

### Menus

Cupertino-style context menus with glass backdrop:

```kotlin
CupertinoDropdownMenu(...)       // Popup menu
IosContextMenuOverlay(...)       // Long-press context menu
GlassMoreMenu(...)               // More menu with glass surface
```

### Typography Usage

```kotlin
// Screen title
Text(text, fontSize = AppleTokens.TitleLarge, lineHeight = AppleTokens.TitleLargeLineHeight)

// Section header
Text(text, fontSize = AppleTokens.SectionHeader, lineHeight = AppleTokens.SectionHeaderLineHeight)

// Item title
Text(text, fontSize = AppleTokens.ItemTitle, lineHeight = AppleTokens.ItemTitleLineHeight)

// Item subtitle
Text(text, fontSize = AppleTokens.ItemSubtitle, lineHeight = AppleTokens.ItemSubtitleLineHeight)
```

### Icons

SF Symbols-style icons via `SymbolIcon`:

```kotlin
SymbolIcon(
    symbol = sf("house.fill"),
    contentDescription = "Home",
    size = 32.dp,
    tint = iconColor,
    bounceOnEnter = true,
    selected = isSelected,
)
```

---

## 10. Responsive Layout

### Tablet / Wide Screen Support

- **Width threshold:** 840dp (` DesignTokens.Metrics.TabletWidthThreshold`)
- **Side panel:** A glass sidebar replaces the bottom nav on tablets
- **Sidebar width:** 320dp expanded, 72dp collapsed
- **Sidebar has independent glass tuning** (separate blur, saturation, lens, tint settings)

### Adaptive Patterns
- System insets handling (`navigationBarsPadding`, `imePadding`)
- RTL support via `LocalLayoutDirection`
- Font scaling tolerance
- Light/dark theme switching

---

## 11. State Management Pattern

### ViewModel + StateFlow

```kotlin
class SomeViewModel : ViewModel() {
    private val _uiState = MutableStateFlow(SomeUiState())
    val uiState: StateFlow<SomeUiState> = _uiState.asStateFlow()
    
    fun onAction(action: SomeAction) {
        viewModelScope.launch {
            // Update state
        }
    }
}

// In Composable
val viewModel: SomeViewModel = koinViewModel()
val state by viewModel.uiState.collectAsStateWithLifecycle()
```

### CompositionLocal for Cross-Cutting Concerns

Theme, glass config, backdrop, accent colors, haptics, and navigation state are all distributed via `CompositionLocalProvider` at the app root rather than passed through every composable.

### Preferences

```kotlin
val (value, setValue) = rememberPreference(SomeKey, defaultValue = ...)
val enumValue by rememberEnumPreference(SomeEnumKey, EnumType.DEFAULT)
```

---

## 12. Accessibility

- **Touch targets:** Minimum 44dp (iOS standard, enforced via `defaultMinSize`)
- **Content descriptions:** Every interactive control gets one; decorative images are marked decorative
- **Contrast:** WCAG 4.5:1 enforced via `AppleTokens.contrastRatio()` with walk-to-extreme loops
- **Motion:** Respects Android's animator duration scale; reduces/disables glass animation on reduced-motion
- **Font scaling:** Layouts tolerate larger font scales via flexible spacing
- **Haptics:** Custom `OHaptics` system that follows both app setting and system touch feedback

---

## 13. Key Takeaways for Replication

1. **Centralize design tokens** in a shared module — colors, type, spacing, motion, glass params
2. **Build an iOS-style semantic color palette** with light/dark variants (don't lean on Material defaults)
3. **Use continuous rounded rects (squircles)** for all shapes, not standard `RoundedCornerShape`
4. **Prefer springs over tweens** for interactive animations — they're interruptible and feel physical
5. **Extract artwork colors** and use them to tint screens — but always enforce WCAG contrast
6. **Implement glass as a Modifier** (`liquidGlass`) that plugs into any surface with configurable intensity
7. **Gate expensive effects** behind API level and device capability checks with graceful fallbacks
8. **Distribute theme state via CompositionLocals** rather than threading params through every composable
9. **Avoid Material Design components** for user-facing controls — build Cupertino-style custom ones
10. **Pin type sizes and line heights** rather than relying on framework defaults
