#import <Cocoa/Cocoa.h>
#import <CoreGraphics/CoreGraphics.h>
#import <ImageIO/ImageIO.h>
#include "cgs_cursor_bridge.h"

typedef int CGSConnectionID;

extern CGSConnectionID CGSMainConnectionID(void);

extern CGError CGSCopyRegisteredCursorImages(
    CGSConnectionID cid,
    const char *cursorName,
    CGSize *imageSize,
    CGPoint *hotSpot,
    NSUInteger *frameCount,
    CGFloat *frameDuration,
    CFArrayRef *imageArray
);

extern CGError CGSRegisterCursorWithImages(
    CGSConnectionID cid,
    const char *cursorName,
    bool setGlobally,
    bool instantly,
    NSUInteger frameCount,
    CFArrayRef imageArray,
    CGSize cursorSize,
    CGPoint hotspot,
    int *seed,
    CGFloat frameDuration,
    NSInteger repeatCount
);

#define AP_CGS_MAX_FRAMES 24

// ---------------------------------------------------------------------------
// Click-Through Pixel Spark Overlay Window (Zero Focus Steal, 0% Idle CPU)
// ---------------------------------------------------------------------------

typedef struct {
    CGFloat x;
    CGFloat y;
    CGFloat vx;
    CGFloat vy;
    CGFloat size;
    CGFloat r;
    CGFloat g;
    CGFloat b;
} PCSparkParticle;

#define PC_SPARK_COUNT 8

@interface PCSparkView : NSView {
@public
    PCSparkParticle _particles[PC_SPARK_COUNT];
    int _step;
    int _maxSteps;
}
@end

@implementation PCSparkView

- (BOOL)isFlipped {
    return NO;
}

- (void)drawRect:(NSRect)dirtyRect {
    (void)dirtyRect;
    if (_step >= _maxSteps) return;
    CGContextRef ctx = [[NSGraphicsContext currentContext] CGContext];
    if (!ctx) return;

    CGContextSetShouldAntialias(ctx, false);
    CGContextSetInterpolationQuality(ctx, kCGInterpolationNone);

    CGFloat progress = (CGFloat)_step / (CGFloat)_maxSteps;
    CGFloat alpha = (CGFloat)(1.0 - progress * 0.88);

    for (int i = 0; i < PC_SPARK_COUNT; i++) {
        PCSparkParticle p = _particles[i];
        CGFloat px = round(p.x);
        CGFloat py = round(p.y);
        CGFloat sz = p.size;

        // 1px dark pixel ink border so sparks stay crisp on both pure white and pure black windows
        CGContextSetRGBFillColor(ctx, 0.07, 0.08, 0.11, alpha * 0.92);
        CGContextFillRect(ctx, CGRectMake(px - 1.0, py - 1.0, sz + 2.0, sz + 2.0));

        // Inner brand pixel color
        CGContextSetRGBFillColor(ctx, p.r, p.g, p.b, alpha);
        CGContextFillRect(ctx, CGRectMake(px, py, sz, sz));
    }
}

@end

@interface PCPixelSparkController : NSObject
@property (nonatomic, strong) NSWindow *overlayWindow;
@property (nonatomic, strong) PCSparkView *sparkView;
@property (nonatomic, strong) NSTimer *animTimer;
- (void)burstAtScreenPoint:(NSPoint)screenPt palette:(NSArray<NSColor *> *)palette;
@end

@implementation PCPixelSparkController

- (void)ensureWindow {
    if (self.overlayWindow) return;
    NSRect frame = NSMakeRect(0, 0, 96, 96);
    NSWindow *win = [[NSWindow alloc] initWithContentRect:frame
                                                styleMask:NSWindowStyleMaskBorderless
                                                  backing:NSBackingStoreBuffered
                                                    defer:NO];
    [win setOpaque:NO];
    [win setBackgroundColor:[NSColor clearColor]];
    [win setHasShadow:NO];
    [win setIgnoresMouseEvents:YES];
    [win setReleasedWhenClosed:NO];
    [win setLevel:NSScreenSaverWindowLevel];
    [win setCollectionBehavior:(NSWindowCollectionBehaviorCanJoinAllSpaces |
                                NSWindowCollectionBehaviorStationary |
                                NSWindowCollectionBehaviorIgnoresCycle |
                                NSWindowCollectionBehaviorFullScreenAuxiliary)];

    PCSparkView *sv = [[PCSparkView alloc] initWithFrame:frame];
    sv->_step = 99;
    sv->_maxSteps = 12;
    [win setContentView:sv];

    self.overlayWindow = win;
    self.sparkView = sv;
}

- (void)burstAtScreenPoint:(NSPoint)screenPt palette:(NSArray<NSColor *> *)palette {
    [self ensureWindow];
    [self.animTimer invalidate];
    self.animTimer = nil;

    NSArray<NSColor *> *cols = (palette && palette.count > 0) ? palette : @[
        [NSColor colorWithSRGBRed:0.92 green:0.42 blue:0.28 alpha:1.0],
        [NSColor colorWithSRGBRed:0.98 green:0.80 blue:0.08 alpha:1.0],
        [NSColor colorWithSRGBRed:0.22 green:0.74 blue:0.97 alpha:1.0]
    ];

    PCSparkView *sv = self.sparkView;
    sv->_step = 0;
    sv->_maxSteps = 12;

    for (int i = 0; i < PC_SPARK_COUNT; i++) {
        double angle = ((M_PI * 2.0) * (double)i / (double)PC_SPARK_COUNT) + ((i % 2 == 0) ? 0.18 : -0.14);
        double speed = (i % 2 == 0) ? 2.8 : 2.0;
        NSColor *c = [cols[(NSUInteger)i % cols.count] colorUsingColorSpace:[NSColorSpace sRGBColorSpace]];
        CGFloat r = 0.95, g = 0.55, b = 0.30, a = 1.0;
        if (c) [c getRed:&r green:&g blue:&b alpha:&a];

        sv->_particles[i].x = 48.0 + cos(angle) * 4.0;
        sv->_particles[i].y = 48.0 + sin(angle) * 4.0;
        sv->_particles[i].vx = (CGFloat)(cos(angle) * speed);
        sv->_particles[i].vy = (CGFloat)(sin(angle) * speed);
        sv->_particles[i].size = (i % 3 == 0) ? 4.0 : 3.0;
        sv->_particles[i].r = r;
        sv->_particles[i].g = g;
        sv->_particles[i].b = b;
    }

    [self.overlayWindow setFrameOrigin:NSMakePoint(round(screenPt.x - 48.0), round(screenPt.y - 48.0))];
    [sv setNeedsDisplay:YES];
    [self.overlayWindow orderFrontRegardless];

    self.animTimer = [NSTimer timerWithTimeInterval:(1.0 / 60.0)
                                             target:self
                                           selector:@selector(tickSpark:)
                                           userInfo:nil
                                            repeats:YES];
    [[NSRunLoop mainRunLoop] addTimer:self.animTimer forMode:NSRunLoopCommonModes];
}

- (void)tickSpark:(NSTimer *)timer {
    (void)timer;
    PCSparkView *sv = self.sparkView;
    if (!sv) return;
    sv->_step += 1;
    if (sv->_step >= sv->_maxSteps) {
        [self.animTimer invalidate];
        self.animTimer = nil;
        [self.overlayWindow orderOut:nil];
        return;
    }
    for (int i = 0; i < PC_SPARK_COUNT; i++) {
        sv->_particles[i].x += sv->_particles[i].vx;
        sv->_particles[i].y += sv->_particles[i].vy;
        sv->_particles[i].vx *= 0.88;
        sv->_particles[i].vy = sv->_particles[i].vy * 0.88 - 0.12;
    }
    [sv setNeedsDisplay:YES];
}

@end

// ---------------------------------------------------------------------------
// Global Live FX State (Main-Queue Coordinated)
// ---------------------------------------------------------------------------

static BOOL g_daemonStarted = NO;
static BOOL g_liveFxEnabled = YES;
static BOOL g_hasActiveTheme = NO;
static BOOL g_isMouseDown = NO;
static BOOL g_isClickSwapped = NO;
static BOOL g_isSleeping = NO;
static BOOL g_isPreviewingRole = NO;
static BOOL g_inFeelStage = NO;
static BOOL g_feelCursorHidden = NO;
static uint64_t g_clickGen = 0;
static uint64_t g_previewGen = 0;
static CFAbsoluteTime g_lastActivityTime = 0;
static NSPoint g_lastMouseLoc = {0, 0};

static NSMutableDictionary<NSString *, NSDictionary *> *g_cachedRoles = nil;
static NSArray<NSColor *> *g_activePalette = nil;
static PCPixelSparkController *g_sparkCtrl = nil;
static id g_globalEventMonitor = nil;
static id g_localEventMonitor = nil;
static NSTimer *g_idleCheckTimer = nil;

static NSColor *ap_color_from_hex(NSString *hexStr) {
    if (![hexStr isKindOfClass:[NSString class]]) return nil;
    NSString *clean = [hexStr stringByTrimmingCharactersInSet:[NSCharacterSet characterSetWithCharactersInString:@"# "]];
    if (clean.length != 6) return nil;
    unsigned int rgb = 0;
    if (![[NSScanner scannerWithString:clean] scanHexInt:&rgb]) return nil;
    CGFloat r = ((rgb >> 16) & 0xFF) / 255.0;
    CGFloat g = ((rgb >> 8) & 0xFF) / 255.0;
    CGFloat b = (rgb & 0xFF) / 255.0;
    return [NSColor colorWithSRGBRed:r green:g blue:b alpha:1.0];
}

static void ap_run_on_main(dispatch_block_t block) {
    if ([NSThread isMainThread]) {
        block();
    } else {
        dispatch_async(dispatch_get_main_queue(), block);
    }
}

// ---------------------------------------------------------------------------
// macOS CoreGraphics Cursor Slot Definitions
// ---------------------------------------------------------------------------

static NSArray<NSString *> *ap_all_macos_cursor_ids(void) {
    return @[
        @"com.apple.coregraphics.Arrow",
        @"com.apple.coregraphics.ArrowS",
        @"com.apple.coregraphics.IBeam",
        @"com.apple.coregraphics.IBeamS",
        @"com.apple.coregraphics.Wait",
        @"com.apple.cursor.4",
        @"com.apple.cursor.13",
        @"com.apple.coregraphics.PointingHand",
        @"com.apple.cursor.12",
        @"com.apple.cursor.11",
        @"com.apple.cursor.7",
        @"com.apple.cursor.20",
        @"com.apple.coregraphics.Crosshair",
        @"com.apple.cursor.17",
        @"com.apple.cursor.18",
        @"com.apple.cursor.19",
        @"com.apple.cursor.27",
        @"com.apple.cursor.28",
        @"com.apple.cursor.38",
        @"com.apple.cursor.21",
        @"com.apple.cursor.22",
        @"com.apple.cursor.23",
        @"com.apple.cursor.24",
        @"com.apple.cursor.31",
        @"com.apple.cursor.32",
        @"com.apple.cursor.36",
        @"com.apple.cursor.33",
        @"com.apple.cursor.34",
        @"com.apple.cursor.35",
        @"com.apple.cursor.29",
        @"com.apple.cursor.30",
        @"com.apple.cursor.37",
        @"com.apple.cursor.39",
        @"com.apple.cursor.3",
        @"com.apple.coregraphics.OperationNotAllowed",
        @"com.apple.cursor.40"
    ];
}

static NSDictionary<NSString *, NSArray<NSString *> *> *ap_role_to_macos_ids(void) {
    return @{
        @"default":     @[@"com.apple.coregraphics.Arrow", @"com.apple.coregraphics.ArrowS"],
        @"text":        @[@"com.apple.coregraphics.IBeam", @"com.apple.coregraphics.IBeamS"],
        @"wait":        @[@"com.apple.coregraphics.Wait"],
        @"progress":    @[@"com.apple.cursor.4"],
        @"pointer":     @[@"com.apple.cursor.13", @"com.apple.coregraphics.PointingHand"],
        @"grab":        @[@"com.apple.cursor.12"],
        @"grabbing":    @[@"com.apple.cursor.11"],
        @"crosshair":   @[@"com.apple.cursor.7", @"com.apple.cursor.20", @"com.apple.coregraphics.Crosshair"],
        @"ew_resize":   @[@"com.apple.cursor.17", @"com.apple.cursor.18", @"com.apple.cursor.19", @"com.apple.cursor.27", @"com.apple.cursor.28", @"com.apple.cursor.38"],
        @"ns_resize":   @[@"com.apple.cursor.21", @"com.apple.cursor.22", @"com.apple.cursor.23", @"com.apple.cursor.31", @"com.apple.cursor.32", @"com.apple.cursor.36"],
        @"nwse_resize": @[@"com.apple.cursor.33", @"com.apple.cursor.34", @"com.apple.cursor.35"],
        @"nesw_resize": @[@"com.apple.cursor.29", @"com.apple.cursor.30", @"com.apple.cursor.37"],
        @"move":        @[@"com.apple.cursor.39"],
        @"not_allowed": @[@"com.apple.cursor.3", @"com.apple.coregraphics.OperationNotAllowed"],
        @"help":        @[@"com.apple.cursor.40"]
    };
}

static BOOL ap_save_cgimage_png(CGImageRef img, NSString *path) {
    NSURL *url = [NSURL fileURLWithPath:path];
    CGImageDestinationRef dest = CGImageDestinationCreateWithURL((__bridge CFURLRef)url, CFSTR("public.png"), 1, NULL);
    if (!dest) return NO;
    CGImageDestinationAddImage(dest, img, NULL);
    BOOL ok = CGImageDestinationFinalize(dest);
    CFRelease(dest);
    return ok;
}

static CGImageRef ap_load_cgimage_png(NSString *path) {
    NSURL *url = [NSURL fileURLWithPath:path];
    CGImageSourceRef src = CGImageSourceCreateWithURL((__bridge CFURLRef)url, NULL);
    if (!src) return NULL;
    CGImageRef img = CGImageSourceCreateImageAtIndex(src, 0, NULL);
    CFRelease(src);
    return img;
}

static CGImageRef ap_load_cgimage_data(NSData *data) {
    CGImageSourceRef src = CGImageSourceCreateWithData((__bridge CFDataRef)data, NULL);
    if (!src) return NULL;
    CGImageRef img = CGImageSourceCreateImageAtIndex(src, 0, NULL);
    CFRelease(src);
    return img;
}

static CGImageRef ap_horizontal_to_vertical_strip(CGImageRef horiz, int frameCount, int targetPx, BOOL smooth) {
    size_t srcW = CGImageGetWidth(horiz);
    size_t srcH = CGImageGetHeight(horiz);
    if (srcW == 0 || srcH == 0 || frameCount <= 0) return NULL;
    size_t cellW = srcW / (size_t)frameCount;
    size_t totalH = (size_t)targetPx * (size_t)frameCount;

    CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
    CGContextRef ctx = CGBitmapContextCreate(
        NULL,
        (size_t)targetPx,
        totalH,
        8,
        (size_t)targetPx * 4,
        cs,
        kCGImageAlphaPremultipliedLast | kCGBitmapByteOrder32Big
    );
    CGColorSpaceRelease(cs);
    if (!ctx) return NULL;

    CGContextSetInterpolationQuality(ctx, smooth ? kCGInterpolationHigh : kCGInterpolationNone);
    CGContextClearRect(ctx, CGRectMake(0, 0, targetPx, totalH));

    for (int i = 0; i < frameCount; i++) {
        CGRect cropRect = CGRectMake(i * cellW, 0, cellW, srcH);
        CGImageRef sub = CGImageCreateWithImageInRect(horiz, cropRect);
        if (sub) {
            CGFloat destY = (CGFloat)((frameCount - 1 - i) * targetPx);
            CGContextDrawImage(ctx, CGRectMake(0, destY, targetPx, targetPx), sub);
            CGImageRelease(sub);
        }
    }

    CGImageRef outImg = CGBitmapContextCreateImage(ctx);
    CGContextRelease(ctx);
    return outImg;
}

static void ap_write_msg(char *out_msg, int out_msg_len, NSString *s) {
    if (!out_msg || out_msg_len <= 0) return;
    const char *utf8 = [s UTF8String];
    if (!utf8) utf8 = "";
    snprintf(out_msg, (size_t)out_msg_len, "%s", utf8);
}

static NSString *ap_ota_sprites_dir(NSString *stateDir) {
    return stateDir ? [stateDir stringByAppendingPathComponent:@"ota-sprites"] : nil;
}

static NSDictionary *ap_load_effective_manifest(NSString *spritesRoot, NSString *stateDir) {
    NSString *otaManifestPath = [ap_ota_sprites_dir(stateDir) stringByAppendingPathComponent:@"manifest.json"];
    if (otaManifestPath && [[NSFileManager defaultManager] fileExistsAtPath:otaManifestPath]) {
        NSData *od = [NSData dataWithContentsOfFile:otaManifestPath];
        if (od) {
            NSDictionary *om = [NSJSONSerialization JSONObjectWithData:od options:0 error:nil];
            if ([om isKindOfClass:[NSDictionary class]] && [om[@"mascots"] isKindOfClass:[NSArray class]]) {
                return om;
            }
        }
    }
    if (!spritesRoot) return nil;
    NSData *bd = [NSData dataWithContentsOfFile:[spritesRoot stringByAppendingPathComponent:@"manifest.json"]];
    if (!bd) return nil;
    NSDictionary *bm = [NSJSONSerialization JSONObjectWithData:bd options:0 error:nil];
    return [bm isKindOfClass:[NSDictionary class]] ? bm : nil;
}

static NSString *ap_resolve_strip2x_path(NSString *spritesRoot, NSString *stateDir, NSString *themeId, NSString *roleId) {
    NSString *fn = [NSString stringWithFormat:@"%@_strip_2x.png", roleId];
    NSString *otaDir = ap_ota_sprites_dir(stateDir);
    if (otaDir) {
        NSString *otaCandidate = [[otaDir stringByAppendingPathComponent:themeId] stringByAppendingPathComponent:fn];
        if ([[NSFileManager defaultManager] fileExistsAtPath:otaCandidate]) {
            return otaCandidate;
        }
    }
    if (!spritesRoot) return nil;
    return [[spritesRoot stringByAppendingPathComponent:themeId] stringByAppendingPathComponent:fn];
}

static BOOL ap_theme_uses_smooth_sticker(NSDictionary *manifest, NSString *themeId) {
    for (NSDictionary *m in manifest[@"mascots"]) {
        if ([m[@"id"] isEqualToString:themeId]) {
            return [m[@"renderStyle"] isEqualToString:@"sticker"];
        }
    }
    return NO;
}

static NSDictionary *ap_build_role_entry(NSString *spritesRoot, NSString *stateDir, NSString *themeId, NSString *roleId, NSDictionary *spec, double targetPtSize, BOOL smooth) {
    if (!spec) return nil;
    NSString *strip2xPath = ap_resolve_strip2x_path(spritesRoot, stateDir, themeId, roleId);
    if (!strip2xPath) return nil;
    CGImageRef horiz = ap_load_cgimage_png(strip2xPath);
    if (!horiz) return nil;

    int ptInt = (int)llround(targetPtSize);
    CGImageRef v1x = ap_horizontal_to_vertical_strip(horiz, 4, ptInt, smooth);
    CGImageRef v2x = ap_horizontal_to_vertical_strip(horiz, 4, ptInt * 2, smooth);
    CGImageRef v4x = ap_horizontal_to_vertical_strip(horiz, 4, ptInt * 4, smooth);
    CGImageRelease(horiz);

    if (!v1x || !v2x || !v4x) {
        if (v1x) CGImageRelease(v1x);
        if (v2x) CGImageRelease(v2x);
        if (v4x) CGImageRelease(v4x);
        return nil;
    }

    NSArray *imgObjs = @[
        (__bridge_transfer id)v1x,
        (__bridge_transfer id)v2x,
        (__bridge_transfer id)v4x
    ];

    NSArray *hsArr = spec[@"hotspot"];
    double scaleRatio = targetPtSize / 32.0;
    double hxVal = [hsArr[0] doubleValue] * scaleRatio;
    double hyVal = [hsArr[1] doubleValue] * scaleRatio;
    double fps = [spec[@"fps"] doubleValue];
    double frameDur = 1.0 / (fps > 0.5 ? fps : 4.0);

    return @{
        @"images": imgObjs,
        @"ptSize": @(targetPtSize),
        @"hotX": @(hxVal),
        @"hotY": @(hyVal),
        @"frameDuration": @(frameDur)
    };
}

static void ap_register_role_entry_on_ids(NSDictionary *entry, NSArray<NSString *> *macIds) {
    if (!entry || !macIds) return;
    NSArray *imgs = entry[@"images"];
    if (!imgs || imgs.count == 0) return;
    double pt = [entry[@"ptSize"] doubleValue];
    CGSize csz = CGSizeMake(pt, pt);
    CGPoint hs = CGPointMake([entry[@"hotX"] doubleValue], [entry[@"hotY"] doubleValue]);
    CGFloat dur = (CGFloat)[entry[@"frameDuration"] doubleValue];
    CGSConnectionID cid = CGSMainConnectionID();

    for (NSString *macId in macIds) {
        int seed = 0;
        CGSRegisterCursorWithImages(cid, [macId UTF8String], true, true, 4, (__bridge CFArrayRef)imgs, csz, hs, &seed, dur, 0);
    }
}

static void ap_restore_live_primary_cursors(void) {
    NSDictionary *defEntry = g_cachedRoles[@"default"];
    NSDictionary *ptrEntry = g_cachedRoles[@"pointer"];
    if (defEntry) {
        ap_register_role_entry_on_ids(defEntry, @[@"com.apple.coregraphics.Arrow", @"com.apple.coregraphics.ArrowS"]);
    }
    if (ptrEntry) {
        ap_register_role_entry_on_ids(ptrEntry, @[@"com.apple.cursor.13", @"com.apple.coregraphics.PointingHand"]);
    }
}

static NSDictionary *ap_read_state_json(NSString *stateDir) {
    if (!stateDir) return nil;
    NSData *d = [NSData dataWithContentsOfFile:[stateDir stringByAppendingPathComponent:@"state.json"]];
    if (!d) return nil;
    NSDictionary *obj = [NSJSONSerialization JSONObjectWithData:d options:0 error:nil];
    return [obj isKindOfClass:[NSDictionary class]] ? obj : nil;
}

static void ap_save_active_state(NSString *stateDir, NSString *themeId, double ptSize, BOOL liveFx) {
    if (!stateDir) return;
    NSFileManager *fm = [NSFileManager defaultManager];
    [fm createDirectoryAtPath:stateDir withIntermediateDirectories:YES attributes:nil error:nil];
    NSDictionary *st = @{
        @"activeTheme": themeId ?: [NSNull null],
        @"cursorSize": @(ptSize),
        @"liveFxEnabled": @(liveFx),
        @"updatedAt": @([[NSDate date] timeIntervalSince1970])
    };
    NSData *jd = [NSJSONSerialization dataWithJSONObject:st options:NSJSONWritingPrettyPrinted error:nil];
    [jd writeToFile:[stateDir stringByAppendingPathComponent:@"state.json"] atomically:YES];
}

// Populates in-memory Live FX cache for fast (<0.3ms) click/sleep/preview cursor swaps
static void ap_populate_live_cache(NSDictionary *manifest, NSString *spritesRoot, NSString *stateDir, NSString *themeId, double ptSize, NSDictionary<NSString *, NSDictionary *> *prebuilt) {
    if (!manifest || !spritesRoot || !themeId || [themeId hasPrefix:@"custom:"]) return;
    NSMutableDictionary<NSString *, NSDictionary *> *roleSpecs = [NSMutableDictionary dictionary];
    for (NSDictionary *s in manifest[@"states"]) roleSpecs[s[@"id"]] = s;
    for (NSDictionary *s in manifest[@"extraOsStates"]) roleSpecs[s[@"id"]] = s;

    BOOL smooth = ap_theme_uses_smooth_sticker(manifest, themeId);
    NSArray<NSString *> *liveKeys = @[@"default", @"pointer", @"click", @"sleep", @"wait", @"progress", @"help"];
    NSMutableDictionary<NSString *, NSDictionary *> *cache = [NSMutableDictionary dictionaryWithCapacity:liveKeys.count];

    for (NSString *rk in liveKeys) {
        NSDictionary *entry = prebuilt ? prebuilt[rk] : nil;
        if (!entry) {
            entry = ap_build_role_entry(spritesRoot, stateDir, themeId, rk, roleSpecs[rk], ptSize, smooth);
        }
        if (entry) {
            cache[rk] = entry;
        }
    }

    NSMutableArray<NSColor *> *pal = [NSMutableArray array];
    for (NSDictionary *m in manifest[@"mascots"]) {
        if ([m[@"id"] isEqualToString:themeId]) {
            for (NSString *hex in m[@"palette"]) {
                NSColor *c = ap_color_from_hex(hex);
                if (c) [pal addObject:c];
            }
            break;
        }
    }

    ap_run_on_main(^{
        g_cachedRoles = cache;
        g_activePalette = pal.count > 0 ? [pal copy] : nil;
        g_hasActiveTheme = (cache[@"default"] != nil);
        g_isSleeping = NO;
        g_isClickSwapped = NO;
        g_isPreviewingRole = NO;
        g_lastActivityTime = CFAbsoluteTimeGetCurrent();
    });
}

// ---------------------------------------------------------------------------
// Public C API: Backup / Apply / Custom / Restore
// ---------------------------------------------------------------------------

int ap_macos_backup_factory_cursors(const char *backup_dir_c) {
    @autoreleasepool {
        if (!backup_dir_c) return -1;
        NSString *bdir = [NSString stringWithUTF8String:backup_dir_c];
        NSString *manifestPath = [bdir stringByAppendingPathComponent:@"factory_manifest.plist"];
        NSFileManager *fm = [NSFileManager defaultManager];
        NSError *err = nil;
        [fm createDirectoryAtPath:bdir withIntermediateDirectories:YES attributes:nil error:&err];

        NSDictionary *existing = [NSDictionary dictionaryWithContentsOfFile:manifestPath];
        NSMutableDictionary *records = existing ? [existing mutableCopy] : [NSMutableDictionary dictionary];
        BOOL changed = NO;

        CGSConnectionID cid = CGSMainConnectionID();

        for (NSString *ident in ap_all_macos_cursor_ids()) {
            if (records[ident] != nil) {
                continue;
            }
            CGSize sz = CGSizeZero;
            CGPoint hs = CGPointZero;
            NSUInteger fc = 0;
            CGFloat fd = 0;
            CFArrayRef imgs = NULL;
            CGError cgErr = CGSCopyRegisteredCursorImages(cid, [ident UTF8String], &sz, &hs, &fc, &fd, &imgs);
            BOOL looksOverridden = (fc == 4 && fabs(sz.width - sz.height) < 0.1 && (sz.width == 32.0 || sz.width == 40.0 || sz.width == 48.0));
            if (cgErr == kCGErrorSuccess && imgs && CFArrayGetCount(imgs) > 0 && !looksOverridden) {
                CFIndex cnt = CFArrayGetCount(imgs);
                NSMutableArray<NSString *> *files = [NSMutableArray arrayWithCapacity:(NSUInteger)cnt];
                NSString *safeName = [ident stringByReplacingOccurrencesOfString:@"." withString:@"_"];
                for (CFIndex k = 0; k < cnt; k++) {
                    CGImageRef im = (CGImageRef)CFArrayGetValueAtIndex(imgs, k);
                    NSString *fn = [NSString stringWithFormat:@"%@_rep_%ld.png", safeName, (long)k];
                    if (ap_save_cgimage_png(im, [bdir stringByAppendingPathComponent:fn])) {
                        [files addObject:fn];
                    }
                }
                if (files.count > 0) {
                    records[ident] = @{
                        @"width": @(sz.width),
                        @"height": @(sz.height),
                        @"hotX": @(hs.x),
                        @"hotY": @(hs.y),
                        @"frameCount": @(fc > 0 ? fc : 1),
                        @"frameDuration": @(fd),
                        @"files": files
                    };
                    changed = YES;
                }
            }
            if (imgs) CFRelease(imgs);
        }

        if (records.count == 0) return -2;
        if (!changed && existing) return 0;
        BOOL wrote = [records writeToFile:manifestPath atomically:YES];
        return wrote ? 0 : -3;
    }
}

int ap_macos_apply_theme(
    const char *sprites_root_c,
    const char *theme_id_c,
    double target_pt_size,
    const char *state_dir_c,
    char *out_msg,
    int out_msg_len
) {
    @autoreleasepool {
        if (!sprites_root_c || !theme_id_c || !state_dir_c) {
            ap_write_msg(out_msg, out_msg_len, @"参数无效");
            return -1;
        }
        if (target_pt_size < 24.0 || target_pt_size > 96.0) target_pt_size = 32.0;

        NSString *spritesRoot = [NSString stringWithUTF8String:sprites_root_c];
        NSString *themeId = [NSString stringWithUTF8String:theme_id_c];
        NSString *stateDir = [NSString stringWithUTF8String:state_dir_c];
        NSString *backupDir = [stateDir stringByAppendingPathComponent:@"factory-backup"];

        ap_macos_backup_factory_cursors([backupDir UTF8String]);

        NSDictionary *manifest = ap_load_effective_manifest(spritesRoot, stateDir);
        if (!manifest) {
            ap_write_msg(out_msg, out_msg_len, @"未找到 sprites/manifest.json");
            return -2;
        }
        NSMutableDictionary<NSString *, NSDictionary *> *roleSpecs = [NSMutableDictionary dictionary];
        for (NSDictionary *s in manifest[@"states"]) roleSpecs[s[@"id"]] = s;
        for (NSDictionary *s in manifest[@"extraOsStates"]) roleSpecs[s[@"id"]] = s;

        BOOL smooth = ap_theme_uses_smooth_sticker(manifest, themeId);
        NSDictionary<NSString *, NSArray<NSString *> *> *roleMap = ap_role_to_macos_ids();
        NSMutableDictionary<NSString *, NSDictionary *> *builtEntries = [NSMutableDictionary dictionary];
        int appliedRoles = 0;

        for (NSString *roleId in roleMap) {
            NSDictionary *entry = ap_build_role_entry(spritesRoot, stateDir, themeId, roleId, roleSpecs[roleId], target_pt_size, smooth);
            if (!entry) continue;
            ap_register_role_entry_on_ids(entry, roleMap[roleId]);
            builtEntries[roleId] = entry;
            appliedRoles++;
        }

        if (appliedRoles == 0) {
            ap_write_msg(out_msg, out_msg_len, [NSString stringWithFormat:@"未找到主题资源: %@", themeId]);
            return -3;
        }

        NSDictionary *prev = ap_read_state_json(stateDir);
        BOOL liveFx = (prev && prev[@"liveFxEnabled"] != nil) ? [prev[@"liveFxEnabled"] boolValue] : g_liveFxEnabled;
        ap_save_active_state(stateDir, themeId, target_pt_size, liveFx);
        ap_populate_live_cache(manifest, spritesRoot, stateDir, themeId, target_pt_size, builtEntries);

        ap_write_msg(out_msg, out_msg_len, [NSString stringWithFormat:@"已在 macOS 全局激活主题 %@ (%d 组系统光标 + 点击与休眠特效, %.0fpt)", themeId, appliedRoles, target_pt_size]);
        return 0;
    }
}

int ap_macos_apply_custom_png_data_url(
    const char *theme_name_c,
    const char *png_base64_c,
    double hot_x_32,
    double hot_y_32,
    double target_pt_size,
    const char *state_dir_c,
    char *out_msg,
    int out_msg_len
) {
    @autoreleasepool {
        if (!png_base64_c || !state_dir_c) return -1;
        if (target_pt_size < 24.0 || target_pt_size > 96.0) target_pt_size = 32.0;

        NSString *stateDir = [NSString stringWithUTF8String:state_dir_c];
        NSString *backupDir = [stateDir stringByAppendingPathComponent:@"factory-backup"];
        ap_macos_backup_factory_cursors([backupDir UTF8String]);

        NSString *b64 = [NSString stringWithUTF8String:png_base64_c];
        NSRange comma = [b64 rangeOfString:@","];
        if (comma.location != NSNotFound) {
            b64 = [b64 substringFromIndex:comma.location + 1];
        }
        NSData *pngData = [[NSData alloc] initWithBase64EncodedString:b64 options:NSDataBase64DecodingIgnoreUnknownCharacters];
        CGImageRef srcImg = pngData ? ap_load_cgimage_data(pngData) : NULL;
        if (!srcImg) {
            ap_write_msg(out_msg, out_msg_len, @"自定义 PNG 解码失败");
            return -2;
        }

        size_t w = CGImageGetWidth(srcImg);
        size_t h = CGImageGetHeight(srcImg);
        int frames = (w >= h * 2 && h > 0) ? (int)(w / h) : 1;
        int ptInt = (int)llround(target_pt_size);

        CGImageRef v1x = ap_horizontal_to_vertical_strip(srcImg, frames, ptInt, NO);
        CGImageRef v2x = ap_horizontal_to_vertical_strip(srcImg, frames, ptInt * 2, NO);
        CGImageRef v4x = ap_horizontal_to_vertical_strip(srcImg, frames, ptInt * 4, NO);
        CGImageRelease(srcImg);

        if (!v1x || !v2x || !v4x) {
            if (v1x) CGImageRelease(v1x);
            if (v2x) CGImageRelease(v2x);
            if (v4x) CGImageRelease(v4x);
            return -3;
        }
        NSArray *imgObjs = @[
            (__bridge_transfer id)v1x,
            (__bridge_transfer id)v2x,
            (__bridge_transfer id)v4x
        ];

        double ratio = target_pt_size / 32.0;
        CGPoint hs = CGPointMake(hot_x_32 * ratio, hot_y_32 * ratio);
        CGSize csz = CGSizeMake(target_pt_size, target_pt_size);
        CGFloat customDur = frames > 1 ? (CGFloat)0.18 : (CGFloat)0.0;

        CGSConnectionID cid = CGSMainConnectionID();
        NSArray<NSString *> *targets = @[
            @"com.apple.coregraphics.Arrow",
            @"com.apple.coregraphics.ArrowS",
            @"com.apple.cursor.13",
            @"com.apple.coregraphics.PointingHand"
        ];
        for (NSString *ident in targets) {
            int seed = 0;
            CGSRegisterCursorWithImages(cid, [ident UTF8String], true, true, (NSUInteger)frames, (__bridge CFArrayRef)imgObjs, csz, hs, &seed, customDur, 0);
        }

        NSString *tname = theme_name_c ? [NSString stringWithUTF8String:theme_name_c] : @"custom";
        NSDictionary *prev = ap_read_state_json(stateDir);
        BOOL liveFx = (prev && prev[@"liveFxEnabled"] != nil) ? [prev[@"liveFxEnabled"] boolValue] : g_liveFxEnabled;
        ap_save_active_state(stateDir, [NSString stringWithFormat:@"custom:%@", tname], target_pt_size, liveFx);

        ap_run_on_main(^{
            g_cachedRoles = nil;
            g_activePalette = nil;
            g_hasActiveTheme = YES;
            g_isSleeping = NO;
            g_isClickSwapped = NO;
        });

        ap_write_msg(out_msg, out_msg_len, [NSString stringWithFormat:@"已在 macOS 全局应用自定义指针「%@」", tname]);
        return 0;
    }
}

static CGImageRef ap_resample_vertical_strip(CGImageRef srcStrip, NSUInteger srcFrames, NSUInteger outFrames) {
    if (!srcStrip || srcFrames == 0 || outFrames == 0) return NULL;
    size_t cellW = CGImageGetWidth(srcStrip);
    size_t srcTotalH = CGImageGetHeight(srcStrip);
    size_t cellH = srcTotalH / srcFrames;
    if (cellW == 0 || cellH == 0) return NULL;
    size_t outTotalH = cellH * outFrames;

    CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
    CGContextRef ctx = CGBitmapContextCreate(
        NULL,
        cellW,
        outTotalH,
        8,
        cellW * 4,
        cs,
        kCGImageAlphaPremultipliedLast | kCGBitmapByteOrder32Big
    );
    CGColorSpaceRelease(cs);
    if (!ctx) return NULL;

    for (NSUInteger i = 0; i < outFrames; i++) {
        NSUInteger srcIdx = (i * srcFrames) / outFrames;
        CGRect crop = CGRectMake(0, (CGFloat)(srcIdx * cellH), (CGFloat)cellW, (CGFloat)cellH);
        CGImageRef sub = CGImageCreateWithImageInRect(srcStrip, crop);
        if (sub) {
            CGFloat destY = (CGFloat)((outFrames - 1 - i) * cellH);
            CGContextDrawImage(ctx, CGRectMake(0, destY, (CGFloat)cellW, (CGFloat)cellH), sub);
            CGImageRelease(sub);
        }
    }
    CGImageRef outImg = CGBitmapContextCreateImage(ctx);
    CGContextRelease(ctx);
    return outImg;
}

int ap_macos_restore_defaults(
    const char *state_dir_c,
    char *out_msg,
    int out_msg_len
) {
    @autoreleasepool {
        if (!state_dir_c) return -1;
        NSString *stateDir = [NSString stringWithUTF8String:state_dir_c];
        NSString *bdir = [stateDir stringByAppendingPathComponent:@"factory-backup"];
        NSString *manifestPath = [bdir stringByAppendingPathComponent:@"factory_manifest.plist"];
        NSDictionary *records = [NSDictionary dictionaryWithContentsOfFile:manifestPath];

        ap_run_on_main(^{
            g_hasActiveTheme = NO;
            g_cachedRoles = nil;
            g_activePalette = nil;
            g_isSleeping = NO;
            g_isClickSwapped = NO;
            g_isPreviewingRole = NO;
            g_clickGen++;
            g_previewGen++;
        });

        if (!records || records.count == 0) {
            ap_write_msg(out_msg, out_msg_len, @"当前已是系统原厂默认指针");
            return 0;
        }

        CGSConnectionID cid = CGSMainConnectionID();
        int restored = 0;
        for (NSString *ident in records) {
            NSDictionary *rec = records[ident];
            NSArray<NSString *> *files = rec[@"files"];
            NSUInteger origFc = [rec[@"frameCount"] unsignedIntegerValue];
            if (origFc == 0) origFc = 1;
            NSUInteger outFc = origFc > AP_CGS_MAX_FRAMES ? AP_CGS_MAX_FRAMES : origFc;
            double origFd = [rec[@"frameDuration"] doubleValue];
            CGFloat outFd = (origFc > outFc && outFc > 0)
                ? (CGFloat)(origFd * ((double)origFc / (double)outFc))
                : (CGFloat)origFd;

            NSMutableArray *cgList = [NSMutableArray arrayWithCapacity:files.count];
            for (NSString *fn in files) {
                CGImageRef im = ap_load_cgimage_png([bdir stringByAppendingPathComponent:fn]);
                if (im) {
                    if (origFc > outFc) {
                        CGImageRef resampled = ap_resample_vertical_strip(im, origFc, outFc);
                        CGImageRelease(im);
                        if (resampled) {
                            [cgList addObject:(__bridge_transfer id)resampled];
                        }
                    } else {
                        [cgList addObject:(__bridge_transfer id)im];
                    }
                }
            }
            if (cgList.count > 0) {
                CGSize sz = CGSizeMake([rec[@"width"] doubleValue], [rec[@"height"] doubleValue]);
                CGPoint hs = CGPointMake([rec[@"hotX"] doubleValue], [rec[@"hotY"] doubleValue]);
                int seed = 0;
                CGError regErr = CGSRegisterCursorWithImages(
                    cid,
                    [ident UTF8String],
                    true,
                    true,
                    outFc,
                    (__bridge CFArrayRef)cgList,
                    sz,
                    hs,
                    &seed,
                    outFd,
                    0
                );
                if (regErr == kCGErrorSuccess) {
                    restored++;
                }
            }
        }

        NSDictionary *prev = ap_read_state_json(stateDir);
        BOOL liveFx = (prev && prev[@"liveFxEnabled"] != nil) ? [prev[@"liveFxEnabled"] boolValue] : g_liveFxEnabled;
        ap_save_active_state(stateDir, nil, 32.0, liveFx);
        ap_write_msg(out_msg, out_msg_len, [NSString stringWithFormat:@"已无损还原 macOS 原厂默认指针 (%d 项系统光标)", restored]);
        return 0;
    }
}

// ---------------------------------------------------------------------------
// Global Live Interactive FX Daemon (Click Deformation + Sparks + 4s Sleep)
// ---------------------------------------------------------------------------

static void ap_set_feel_stage_active_main(BOOL active) {
    g_inFeelStage = active;
    if (active && [NSApp isActive]) {
        if (!g_feelCursorHidden) {
            [NSCursor hide];
            g_feelCursorHidden = YES;
        }
    } else {
        g_inFeelStage = NO;
        if (g_feelCursorHidden) {
            [NSCursor unhide];
            g_feelCursorHidden = NO;
        }
    }
}

static BOOL ap_pointer_is_inside_active_app_window(NSPoint screenPt) {
    if (![NSApp isActive]) return NO;
    for (NSWindow *win in [NSApp windows]) {
        if (win.isVisible && win.level == NSNormalWindowLevel && NSPointInRect(screenPt, win.frame)) {
            return YES;
        }
    }
    return NO;
}

static void ap_handle_mouse_event(NSEvent *ev) {
    if (!ev) return;
    NSEventType t = ev.type;
    NSPoint loc = [NSEvent mouseLocation];

    if (g_inFeelStage) {
        if (!ap_pointer_is_inside_active_app_window(loc)) {
            ap_set_feel_stage_active_main(NO);
        } else {
            // Inside `#feelStage` simulated preview trackpad: keep OS hardware cursor hidden
            // and suppress global click swap + native spark overlay so zero double-cursor overlap occurs!
            g_lastActivityTime = CFAbsoluteTimeGetCurrent();
            g_lastMouseLoc = loc;
            return;
        }
    }

    if (t == NSEventTypeLeftMouseDown) {
        g_lastActivityTime = CFAbsoluteTimeGetCurrent();
        g_lastMouseLoc = loc;
        g_isMouseDown = YES;

        if (!g_liveFxEnabled || !g_hasActiveTheme) return;

        g_isSleeping = NO;
        g_isPreviewingRole = NO;
        g_previewGen++;
        g_clickGen++;

        NSDictionary *clickEntry = g_cachedRoles[@"click"];
        if (clickEntry) {
            ap_register_role_entry_on_ids(clickEntry, @[
                @"com.apple.coregraphics.Arrow",
                @"com.apple.coregraphics.ArrowS",
                @"com.apple.cursor.13",
                @"com.apple.coregraphics.PointingHand"
            ]);
            g_isClickSwapped = YES;
        }

        if (!g_sparkCtrl) {
            g_sparkCtrl = [[PCPixelSparkController alloc] init];
        }
        [g_sparkCtrl burstAtScreenPoint:loc palette:g_activePalette];
    }
    else if (t == NSEventTypeLeftMouseUp) {
        g_lastActivityTime = CFAbsoluteTimeGetCurrent();
        g_isMouseDown = NO;

        if (g_isClickSwapped) {
            uint64_t gen = g_clickGen;
            dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(165 * NSEC_PER_MSEC)), dispatch_get_main_queue(), ^{
                if (gen == g_clickGen && !g_isMouseDown && g_hasActiveTheme && !g_isPreviewingRole) {
                    ap_restore_live_primary_cursors();
                    g_isClickSwapped = NO;
                }
            });
        }
    }
    else if (t == NSEventTypeMouseMoved || t == NSEventTypeLeftMouseDragged || t == NSEventTypeRightMouseDown || t == NSEventTypeScrollWheel) {
        double dx = loc.x - g_lastMouseLoc.x;
        double dy = loc.y - g_lastMouseLoc.y;
        if ((dx * dx + dy * dy) >= 2.25 || t == NSEventTypeRightMouseDown || t == NSEventTypeScrollWheel) {
            g_lastMouseLoc = loc;
            g_lastActivityTime = CFAbsoluteTimeGetCurrent();
            if (g_isSleeping) {
                g_isSleeping = NO;
                if (g_hasActiveTheme && !g_isClickSwapped && !g_isPreviewingRole) {
                    ap_restore_live_primary_cursors();
                }
            }
        }
    }
}

static void ap_idle_timer_tick(void) {
    CFAbsoluteTime now = CFAbsoluteTimeGetCurrent();
    NSPoint loc = [NSEvent mouseLocation];
    NSUInteger pressed = [NSEvent pressedMouseButtons];

    if (g_inFeelStage) {
        if (!ap_pointer_is_inside_active_app_window(loc)) {
            ap_set_feel_stage_active_main(NO);
        } else {
            g_lastActivityTime = now;
            g_lastMouseLoc = loc;
            return;
        }
    }

    double dx = loc.x - g_lastMouseLoc.x;
    double dy = loc.y - g_lastMouseLoc.y;
    if ((dx * dx + dy * dy) >= 4.0) {
        g_lastMouseLoc = loc;
        g_lastActivityTime = now;
        if (g_isSleeping) {
            g_isSleeping = NO;
            if (g_hasActiveTheme && !g_isClickSwapped && !g_isPreviewingRole) {
                ap_restore_live_primary_cursors();
            }
        }
    }

    // Safety guard: never allow click pose to stick if mouse button was released during a system modal drag
    if (g_isClickSwapped && (pressed & 1) == 0 && (now - g_lastActivityTime) > 0.35) {
        g_isMouseDown = NO;
        g_isClickSwapped = NO;
        if (g_hasActiveTheme && !g_isPreviewingRole) {
            ap_restore_live_primary_cursors();
        }
    }

    // 4-second AFK Sleep Zzz trigger
    if (g_liveFxEnabled && g_hasActiveTheme && !g_isSleeping && !g_isMouseDown && !g_isPreviewingRole && pressed == 0) {
        if ((now - g_lastActivityTime) >= 4.0) {
            NSDictionary *sleepEntry = g_cachedRoles[@"sleep"];
            if (sleepEntry) {
                g_isSleeping = YES;
                ap_register_role_entry_on_ids(sleepEntry, @[
                    @"com.apple.coregraphics.Arrow",
                    @"com.apple.coregraphics.ArrowS"
                ]);
            }
        }
    }
}

void ap_macos_start_live_fx_daemon(const char *sprites_root_c, const char *state_dir_c) {
    NSString *spritesRoot = sprites_root_c ? [NSString stringWithUTF8String:sprites_root_c] : nil;
    NSString *stateDir = state_dir_c ? [NSString stringWithUTF8String:state_dir_c] : nil;

    NSDictionary *st = ap_read_state_json(stateDir);
    BOOL initialFx = YES;
    NSString *savedTheme = nil;
    double savedPt = 40.0;
    if (st) {
        if (st[@"liveFxEnabled"] != nil) initialFx = [st[@"liveFxEnabled"] boolValue];
        if ([st[@"activeTheme"] isKindOfClass:[NSString class]]) savedTheme = st[@"activeTheme"];
        if (st[@"cursorSize"] != nil) savedPt = [st[@"cursorSize"] doubleValue];
    }

    if (savedTheme && spritesRoot && ![savedTheme hasPrefix:@"custom:"]) {
        NSDictionary *manifest = ap_load_effective_manifest(spritesRoot, stateDir);
        if (manifest) {
            ap_populate_live_cache(manifest, spritesRoot, stateDir, savedTheme, savedPt, nil);
        }
    }

    ap_run_on_main(^{
        g_liveFxEnabled = initialFx;
        if (g_daemonStarted) return;
        g_daemonStarted = YES;
        g_lastMouseLoc = [NSEvent mouseLocation];
        g_lastActivityTime = CFAbsoluteTimeGetCurrent();

        NSEventMask mask = (NSEventMaskLeftMouseDown |
                            NSEventMaskLeftMouseUp |
                            NSEventMaskMouseMoved |
                            NSEventMaskLeftMouseDragged |
                            NSEventMaskRightMouseDown |
                            NSEventMaskScrollWheel);

        g_globalEventMonitor = [NSEvent addGlobalMonitorForEventsMatchingMask:mask handler:^(NSEvent *event) {
            ap_handle_mouse_event(event);
        }];

        g_localEventMonitor = [NSEvent addLocalMonitorForEventsMatchingMask:mask handler:^NSEvent *(NSEvent *event) {
            ap_handle_mouse_event(event);
            return event;
        }];

        g_idleCheckTimer = [NSTimer timerWithTimeInterval:0.5 repeats:YES block:^(NSTimer *timer) {
            (void)timer;
            ap_idle_timer_tick();
        }];
        [[NSRunLoop mainRunLoop] addTimer:g_idleCheckTimer forMode:NSRunLoopCommonModes];

        [[NSNotificationCenter defaultCenter] addObserverForName:NSApplicationDidResignActiveNotification
                                                          object:nil
                                                           queue:[NSOperationQueue mainQueue]
                                                      usingBlock:^(NSNotification *note) {
            (void)note;
            if (g_inFeelStage || g_feelCursorHidden) {
                ap_set_feel_stage_active_main(NO);
            }
        }];
    });
}

void ap_macos_set_feel_stage_hover(bool hovering) {
    ap_run_on_main(^{
        ap_set_feel_stage_active_main(hovering ? YES : NO);
    });
}

void ap_macos_set_live_fx_enabled(bool enabled, const char *state_dir_c) {
    NSString *stateDir = state_dir_c ? [NSString stringWithUTF8String:state_dir_c] : nil;
    NSDictionary *prev = ap_read_state_json(stateDir);
    NSString *activeTheme = (prev && [prev[@"activeTheme"] isKindOfClass:[NSString class]]) ? prev[@"activeTheme"] : nil;
    double ptSize = (prev && prev[@"cursorSize"] != nil) ? [prev[@"cursorSize"] doubleValue] : 40.0;
    ap_save_active_state(stateDir, activeTheme, ptSize, enabled ? YES : NO);

    ap_run_on_main(^{
        g_liveFxEnabled = enabled ? YES : NO;
        if (!g_liveFxEnabled && g_hasActiveTheme && (g_isSleeping || g_isClickSwapped)) {
            g_isSleeping = NO;
            g_isClickSwapped = NO;
            ap_restore_live_primary_cursors();
        }
    });
}

bool ap_macos_get_live_fx_enabled(void) {
    return g_liveFxEnabled ? true : false;
}

int ap_macos_preview_role(const char *role_id_c, double duration_sec) {
    if (!role_id_c) return -1;
    NSString *roleId = [NSString stringWithUTF8String:role_id_c];
    if (duration_sec < 0.5 || duration_sec > 10.0) duration_sec = 2.4;

    __block int rc = 0;
    void (^work)(void) = ^{
        if (!g_hasActiveTheme || !g_cachedRoles[roleId]) {
            rc = -2;
            return;
        }
        g_isSleeping = NO;
        g_isClickSwapped = NO;
        g_isPreviewingRole = YES;
        uint64_t gen = ++g_previewGen;

        ap_register_role_entry_on_ids(g_cachedRoles[roleId], @[
            @"com.apple.coregraphics.Arrow",
            @"com.apple.coregraphics.ArrowS",
            @"com.apple.cursor.13",
            @"com.apple.coregraphics.PointingHand"
        ]);

        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(duration_sec * NSEC_PER_SEC)), dispatch_get_main_queue(), ^{
            if (gen == g_previewGen) {
                g_isPreviewingRole = NO;
                if (g_hasActiveTheme) {
                    ap_restore_live_primary_cursors();
                }
            }
        });
    };

    if ([NSThread isMainThread]) {
        work();
    } else {
        dispatch_sync(dispatch_get_main_queue(), work);
    }
    return rc;
}

// ---------------------------------------------------------------------------
// Dual-Channel Auto-Update Engine:
// 1. Cloud Theme Pack OTA Hot-Sync (GitHub Pages -> <state_dir>/ota-sprites/)
// 2. Client App Binary Self-Update (GitHub Releases -> quarantine-free .app swap)
// ---------------------------------------------------------------------------

#define PC_OTA_BASE_PRIMARY   @"https://itssigi.github.io/PixCape/sprites"
#define PC_OTA_BASE_FALLBACK  @"https://raw.githubusercontent.com/itsSIGI/PixCape/main/sprites"
#define PC_GH_RELEASES_LATEST @"https://api.github.com/repos/itsSIGI/PixCape/releases/latest"

void ap_macos_free_str(char *s) {
    if (s) free(s);
}

static char *ap_json_strdup(NSDictionary *dict) {
    if (!dict) return strdup("{}");
    NSData *d = [NSJSONSerialization dataWithJSONObject:dict options:0 error:nil];
    if (!d) return strdup("{}");
    NSString *s = [[NSString alloc] initWithData:d encoding:NSUTF8StringEncoding];
    return strdup([s UTF8String] ?: "{}");
}

static NSData *ap_http_get_sync(NSString *urlStr, NSTimeInterval timeoutSec, NSInteger *outStatus) {
    if (!urlStr) return nil;
    NSURL *url = [NSURL URLWithString:urlStr];
    if (!url) return nil;
    NSMutableURLRequest *req = [NSMutableURLRequest requestWithURL:url
                                                       cachePolicy:NSURLRequestReloadIgnoringLocalCacheData
                                                   timeoutInterval:timeoutSec];
    [req setValue:@"PixCape-Desktop/0.2.0" forHTTPHeaderField:@"User-Agent"];
    [req setValue:@"application/json, */*" forHTTPHeaderField:@"Accept"];

    __block NSData *retData = nil;
    __block NSInteger status = 0;
    dispatch_semaphore_t sem = dispatch_semaphore_create(0);
    NSURLSessionDataTask *task = [[NSURLSession sharedSession] dataTaskWithRequest:req
                                                                 completionHandler:^(NSData *data, NSURLResponse *resp, NSError *err) {
        if (!err && [resp isKindOfClass:[NSHTTPURLResponse class]]) {
            status = [(NSHTTPURLResponse *)resp statusCode];
            if (status >= 200 && status < 300) {
                retData = data;
            }
        }
        dispatch_semaphore_signal(sem);
    }];
    [task resume];
    dispatch_semaphore_wait(sem, dispatch_time(DISPATCH_TIME_NOW, (int64_t)((timeoutSec + 2.0) * NSEC_PER_SEC)));
    if (outStatus) *outStatus = status;
    return retData;
}

static int ap_compare_semver(NSString *vA, NSString *vB) {
    NSString *cleanA = [vA stringByTrimmingCharactersInSet:[NSCharacterSet characterSetWithCharactersInString:@"vV "]];
    NSString *cleanB = [vB stringByTrimmingCharactersInSet:[NSCharacterSet characterSetWithCharactersInString:@"vV "]];
    NSArray<NSString *> *pA = [cleanA componentsSeparatedByString:@"."];
    NSArray<NSString *> *pB = [cleanB componentsSeparatedByString:@"."];
    for (NSUInteger i = 0; i < 3; i++) {
        int a = (i < pA.count) ? [pA[i] intValue] : 0;
        int b = (i < pB.count) ? [pB[i] intValue] : 0;
        if (a != b) return (a > b) ? 1 : -1;
    }
    return 0;
}

static NSArray<NSString *> *ap_slice_strip_to_data_urls(NSString *stripPath) {
    CGImageRef strip = ap_load_cgimage_png(stripPath);
    if (!strip) return nil;
    size_t w = CGImageGetWidth(strip);
    size_t h = CGImageGetHeight(strip);
    if (w < 4 || h == 0) {
        CGImageRelease(strip);
        return nil;
    }
    size_t cellW = w / 4;
    NSMutableArray<NSString *> *urls = [NSMutableArray arrayWithCapacity:4];
    for (int i = 0; i < 4; i++) {
        CGImageRef sub = CGImageCreateWithImageInRect(strip, CGRectMake(i * cellW, 0, cellW, h));
        if (!sub) continue;
        NSMutableData *pngData = [NSMutableData data];
        CGImageDestinationRef dest = CGImageDestinationCreateWithData((__bridge CFMutableDataRef)pngData, CFSTR("public.png"), 1, NULL);
        if (dest) {
            CGImageDestinationAddImage(dest, sub, NULL);
            CGImageDestinationFinalize(dest);
            CFRelease(dest);
        }
        CGImageRelease(sub);
        NSString *b64 = [pngData base64EncodedStringWithOptions:0];
        [urls addObject:[NSString stringWithFormat:@"data:image/png;base64,%@", b64 ?: @""]];
    }
    CGImageRelease(strip);
    return (urls.count == 4) ? urls : nil;
}

static NSDictionary *ap_build_ota_frames_patch(NSDictionary *otaManifest, NSDictionary *bundledManifest, NSString *otaDir) {
    if (!otaManifest || !otaDir) return @{};
    NSMutableDictionary<NSString *, NSString *> *bundledHashes = [NSMutableDictionary dictionary];
    if (bundledManifest) {
        for (NSDictionary *m in bundledManifest[@"mascots"]) {
            if (m[@"id"] && m[@"sha256"]) bundledHashes[m[@"id"]] = m[@"sha256"];
        }
    }

    NSMutableDictionary *frames2x = [NSMutableDictionary dictionary];
    NSArray *states = otaManifest[@"states"];
    for (NSDictionary *m in otaManifest[@"mascots"]) {
        NSString *mid = m[@"id"];
        if (!mid) continue;
        NSString *otaSha = m[@"sha256"];
        NSString *bunSha = bundledHashes[mid];
        NSString *mDir = [otaDir stringByAppendingPathComponent:mid];
        if (![[NSFileManager defaultManager] fileExistsAtPath:mDir]) continue;
        if (bunSha && otaSha && [bunSha isEqualToString:otaSha]) continue;

        NSMutableDictionary *roleUrls = [NSMutableDictionary dictionary];
        for (NSDictionary *st in states) {
            NSString *sid = st[@"id"];
            NSString *sp = [mDir stringByAppendingPathComponent:[NSString stringWithFormat:@"%@_strip_2x.png", sid]];
            NSArray<NSString *> *urls = ap_slice_strip_to_data_urls(sp);
            if (urls) roleUrls[sid] = urls;
        }
        if (roleUrls.count > 0) {
            frames2x[mid] = roleUrls;
        }
    }
    return frames2x;
}

char *ap_macos_load_local_ota_patch_json(const char *sprites_root_c, const char *state_dir_c) {
    @autoreleasepool {
        NSString *spritesRoot = sprites_root_c ? [NSString stringWithUTF8String:sprites_root_c] : nil;
        NSString *stateDir = state_dir_c ? [NSString stringWithUTF8String:state_dir_c] : nil;
        NSString *otaDir = ap_ota_sprites_dir(stateDir);
        NSString *otaManifestPath = [otaDir stringByAppendingPathComponent:@"manifest.json"];
        if (!otaManifestPath || ![[NSFileManager defaultManager] fileExistsAtPath:otaManifestPath]) {
            return ap_json_strdup(@{ @"hasPatch": @NO });
        }

        NSData *od = [NSData dataWithContentsOfFile:otaManifestPath];
        NSDictionary *otaManifest = od ? [NSJSONSerialization JSONObjectWithData:od options:0 error:nil] : nil;
        if (![otaManifest isKindOfClass:[NSDictionary class]]) {
            return ap_json_strdup(@{ @"hasPatch": @NO });
        }

        NSData *bd = spritesRoot ? [NSData dataWithContentsOfFile:[spritesRoot stringByAppendingPathComponent:@"manifest.json"]] : nil;
        NSDictionary *bundledManifest = bd ? [NSJSONSerialization JSONObjectWithData:bd options:0 error:nil] : nil;
        NSDictionary *frames2x = ap_build_ota_frames_patch(otaManifest, bundledManifest, otaDir);

        return ap_json_strdup(@{
            @"hasPatch": @(frames2x.count > 0 || [otaManifest[@"mascots"] count] > [bundledManifest[@"mascots"] count]),
            @"manifest": otaManifest,
            @"frames2x": frames2x
        });
    }
}

static NSDictionary *ap_fetch_remote_manifest(NSString **outBaseUrl) {
    for (NSString *base in @[PC_OTA_BASE_PRIMARY, PC_OTA_BASE_FALLBACK]) {
        NSString *url = [NSString stringWithFormat:@"%@/manifest.json?t=%.0f", base, [[NSDate date] timeIntervalSince1970]];
        NSData *d = ap_http_get_sync(url, 7.0, NULL);
        if (d) {
            NSDictionary *obj = [NSJSONSerialization JSONObjectWithData:d options:0 error:nil];
            if ([obj isKindOfClass:[NSDictionary class]] && [obj[@"mascots"] isKindOfClass:[NSArray class]]) {
                if (outBaseUrl) *outBaseUrl = base;
                return obj;
            }
        }
    }
    return nil;
}

static NSArray<NSDictionary *> *ap_diff_mascots(NSDictionary *localManifest, NSDictionary *remoteManifest) {
    NSMutableDictionary<NSString *, NSString *> *localHashes = [NSMutableDictionary dictionary];
    if (localManifest) {
        for (NSDictionary *m in localManifest[@"mascots"]) {
            if (m[@"id"]) localHashes[m[@"id"]] = m[@"sha256"] ?: @"legacy";
        }
    }
    NSMutableArray<NSDictionary *> *changed = [NSMutableArray array];
    for (NSDictionary *rm in remoteManifest[@"mascots"]) {
        NSString *mid = rm[@"id"];
        if (!mid) continue;
        NSString *lSha = localHashes[mid];
        NSString *rSha = rm[@"sha256"];
        if (!lSha || (rSha && ![lSha isEqualToString:rSha])) {
            [changed addObject:rm];
        }
    }
    return changed;
}

char *ap_macos_check_for_updates_json(const char *current_version_c, const char *sprites_root_c, const char *state_dir_c) {
    @autoreleasepool {
        NSString *curVer = current_version_c ? [NSString stringWithUTF8String:current_version_c] : @"0.2.0";
        NSString *spritesRoot = sprites_root_c ? [NSString stringWithUTF8String:sprites_root_c] : nil;
        NSString *stateDir = state_dir_c ? [NSString stringWithUTF8String:state_dir_c] : nil;

        NSDictionary *localManifest = ap_load_effective_manifest(spritesRoot, stateDir);
        NSDictionary *remoteManifest = ap_fetch_remote_manifest(NULL);
        NSArray *changedThemes = remoteManifest ? ap_diff_mascots(localManifest, remoteManifest) : @[];

        BOOL appUpdate = NO;
        NSString *latestVer = curVer;
        NSString *downloadUrl = @"";

        NSData *relData = ap_http_get_sync(PC_GH_RELEASES_LATEST, 7.0, NULL);
        if (relData) {
            NSDictionary *rel = [NSJSONSerialization JSONObjectWithData:relData options:0 error:nil];
            if ([rel isKindOfClass:[NSDictionary class]] && [rel[@"tag_name"] isKindOfClass:[NSString class]]) {
                NSString *tag = rel[@"tag_name"];
                latestVer = [tag stringByTrimmingCharactersInSet:[NSCharacterSet characterSetWithCharactersInString:@"vV "]];
                if (ap_compare_semver(latestVer, curVer) > 0) {
                    appUpdate = YES;
                    NSString *tarUrl = nil;
                    NSString *univDmgUrl = nil;
                    NSString *anyDmgUrl = nil;
                    for (NSDictionary *asset in rel[@"assets"]) {
                        NSString *name = asset[@"name"] ?: @"";
                        NSString *burl = asset[@"browser_download_url"] ?: @"";
                        if ([name hasSuffix:@".app.tar.gz"]) {
                            if ([name containsString:@"universal"] || !tarUrl) tarUrl = burl;
                        } else if ([name hasSuffix:@".dmg"]) {
                            if ([name containsString:@"universal"]) univDmgUrl = burl;
                            else if (!anyDmgUrl) anyDmgUrl = burl;
                        }
                    }
                    downloadUrl = tarUrl ?: (univDmgUrl ?: (anyDmgUrl ?: @""));
                }
            }
        }

        if (!remoteManifest && !relData) {
            return ap_json_strdup(@{
                @"ok": @NO,
                @"message": @"无法连接 GitHub 更新源，请检查网络"
            });
        }

        return ap_json_strdup(@{
            @"ok": @YES,
            @"currentVersion": curVer,
            @"latestVersion": latestVer,
            @"appUpdateAvailable": @(appUpdate && downloadUrl.length > 0),
            @"appDownloadUrl": downloadUrl,
            @"otaUpdateAvailable": @(changedThemes.count > 0),
            @"otaChangedCount": @(changedThemes.count),
            @"remoteThemeCount": @(remoteManifest ? [remoteManifest[@"mascots"] count] : [localManifest[@"mascots"] count])
        });
    }
}

char *ap_macos_sync_ota_themes_json(const char *sprites_root_c, const char *state_dir_c) {
    @autoreleasepool {
        NSString *spritesRoot = sprites_root_c ? [NSString stringWithUTF8String:sprites_root_c] : nil;
        NSString *stateDir = state_dir_c ? [NSString stringWithUTF8String:state_dir_c] : nil;
        if (!stateDir) {
            return ap_json_strdup(@{ @"ok": @NO, @"message": @"状态目录无效" });
        }

        NSString *baseUrl = nil;
        NSDictionary *remoteManifest = ap_fetch_remote_manifest(&baseUrl);
        if (!remoteManifest || !baseUrl) {
            return ap_json_strdup(@{ @"ok": @NO, @"message": @"连接云端主题源失败，请稍后重试" });
        }

        NSDictionary *localManifest = ap_load_effective_manifest(spritesRoot, stateDir);
        NSArray<NSDictionary *> *changed = ap_diff_mascots(localManifest, remoteManifest);
        if (changed.count == 0) {
            return ap_json_strdup(@{
                @"ok": @YES,
                @"updatedCount": @0,
                @"message": [NSString stringWithFormat:@"当前全部 %lu 款云端指针主题已是最新", (unsigned long)[remoteManifest[@"mascots"] count]]
            });
        }

        NSString *otaDir = ap_ota_sprites_dir(stateDir);
        NSFileManager *fm = [NSFileManager defaultManager];
        [fm createDirectoryAtPath:otaDir withIntermediateDirectories:YES attributes:nil error:nil];

        NSMutableArray<NSString *> *allRoles = [NSMutableArray array];
        for (NSDictionary *s in remoteManifest[@"states"]) if (s[@"id"]) [allRoles addObject:s[@"id"]];
        for (NSDictionary *s in remoteManifest[@"extraOsStates"]) if (s[@"id"]) [allRoles addObject:s[@"id"]];

        int syncedThemes = 0;
        for (NSDictionary *m in changed) {
            NSString *mid = m[@"id"];
            NSString *mDir = [otaDir stringByAppendingPathComponent:mid];
            [fm createDirectoryAtPath:mDir withIntermediateDirectories:YES attributes:nil error:nil];
            BOOL okTheme = YES;
            for (NSString *rid in allRoles) {
                NSString *rUrl = [NSString stringWithFormat:@"%@/%@/%@_strip_2x.png", baseUrl, mid, rid];
                NSData *png = ap_http_get_sync(rUrl, 10.0, NULL);
                if (!png || png.length < 64) {
                    okTheme = NO;
                    break;
                }
                [png writeToFile:[mDir stringByAppendingPathComponent:[NSString stringWithFormat:@"%@_strip_2x.png", rid]] atomically:YES];
            }
            if (okTheme) syncedThemes++;
        }

        if (syncedThemes == 0) {
            return ap_json_strdup(@{ @"ok": @NO, @"message": @"下载云端精灵序列帧失败，请稍后重试" });
        }

        NSData *mJson = [NSJSONSerialization dataWithJSONObject:remoteManifest options:NSJSONWritingPrettyPrinted error:nil];
        [mJson writeToFile:[otaDir stringByAppendingPathComponent:@"manifest.json"] atomically:YES];

        // If user's currently active OS cursor theme was updated, hot-refresh it immediately!
        NSDictionary *st = ap_read_state_json(stateDir);
        NSString *activeTheme = (st && [st[@"activeTheme"] isKindOfClass:[NSString class]]) ? st[@"activeTheme"] : nil;
        double ptSize = (st && st[@"cursorSize"] != nil) ? [st[@"cursorSize"] doubleValue] : 40.0;
        if (activeTheme) {
            for (NSDictionary *m in changed) {
                if ([m[@"id"] isEqualToString:activeTheme]) {
                    char dummy[256] = {0};
                    ap_macos_apply_theme(sprites_root_c, [activeTheme UTF8String], ptSize, state_dir_c, dummy, sizeof(dummy));
                    break;
                }
            }
        }

        NSData *bd = spritesRoot ? [NSData dataWithContentsOfFile:[spritesRoot stringByAppendingPathComponent:@"manifest.json"]] : nil;
        NSDictionary *bundledManifest = bd ? [NSJSONSerialization JSONObjectWithData:bd options:0 error:nil] : nil;
        NSDictionary *frames2x = ap_build_ota_frames_patch(remoteManifest, bundledManifest, otaDir);

        return ap_json_strdup(@{
            @"ok": @YES,
            @"updatedCount": @(syncedThemes),
            @"message": [NSString stringWithFormat:@"已云端热同步 %d 款主题（免重装即时生效）", syncedThemes],
            @"patch": @{
                @"hasPatch": @YES,
                @"manifest": remoteManifest,
                @"frames2x": frames2x
            }
        });
    }
}

static int ap_run_tool(NSString *launchPath, NSArray<NSString *> *args) {
    NSTask *task = [[NSTask alloc] init];
    task.launchPath = launchPath;
    task.arguments = args;
    task.standardOutput = [NSPipe pipe];
    task.standardError = [NSPipe pipe];
    @try {
        [task launch];
        [task waitUntilExit];
        return task.terminationStatus;
    } @catch (NSException *ex) {
        (void)ex;
        return -1;
    }
}

int ap_macos_install_app_update(const char *download_url_c, char *out_msg, int out_msg_len) {
    @autoreleasepool {
        if (!download_url_c) {
            ap_write_msg(out_msg, out_msg_len, @"更新地址为空");
            return -1;
        }
        NSString *urlStr = [NSString stringWithUTF8String:download_url_c];
        if (!([urlStr hasPrefix:@"https://github.com/itsSIGI/PixCape/"] ||
              [urlStr hasPrefix:@"https://objects.githubusercontent.com/"])) {
            ap_write_msg(out_msg, out_msg_len, @"已拒绝非官方仓库来源的更新包地址");
            return -2;
        }

        NSString *targetAppPath = [[NSBundle mainBundle] bundlePath];
        if (![targetAppPath hasSuffix:@".app"]) {
            ap_write_msg(out_msg, out_msg_len, @"当前非 .app 包运行模式，请前往 Releases 更新");
            return -3;
        }
        NSString *parentDir = [targetAppPath stringByDeletingLastPathComponent];
        if (![[NSFileManager defaultManager] isWritableFileAtPath:parentDir]) {
            ap_write_msg(out_msg, out_msg_len, [NSString stringWithFormat:@"目录无写入权限: %@", parentDir]);
            return -4;
        }

        NSData *pkgData = ap_http_get_sync(urlStr, 90.0, NULL);
        if (!pkgData || pkgData.length < 1024 * 100) {
            ap_write_msg(out_msg, out_msg_len, @"下载新版本安装包失败，请检查网络");
            return -5;
        }

        NSString *stageDir = [NSTemporaryDirectory() stringByAppendingPathComponent:[NSString stringWithFormat:@"pixcape_update_%d", getpid()]];
        NSString *extractDir = [stageDir stringByAppendingPathComponent:@"extracted"];
        NSFileManager *fm = [NSFileManager defaultManager];
        [fm removeItemAtPath:stageDir error:nil];
        [fm createDirectoryAtPath:extractDir withIntermediateDirectories:YES attributes:nil error:nil];

        NSString *newAppPath = nil;
        if ([urlStr hasSuffix:@".tar.gz"] || [urlStr hasSuffix:@".tgz"]) {
            NSString *tarFile = [stageDir stringByAppendingPathComponent:@"update.tar.gz"];
            [pkgData writeToFile:tarFile atomically:YES];
            if (ap_run_tool(@"/usr/bin/tar", @[@"-xzf", tarFile, @"-C", extractDir]) == 0) {
                for (NSString *item in [fm contentsOfDirectoryAtPath:extractDir error:nil]) {
                    if ([item hasSuffix:@".app"]) {
                        newAppPath = [extractDir stringByAppendingPathComponent:item];
                        break;
                    }
                }
            }
        } else if ([urlStr hasSuffix:@".dmg"]) {
            NSString *dmgFile = [stageDir stringByAppendingPathComponent:@"update.dmg"];
            NSString *mntDir = [stageDir stringByAppendingPathComponent:@"mnt"];
            [pkgData writeToFile:dmgFile atomically:YES];
            [fm createDirectoryAtPath:mntDir withIntermediateDirectories:YES attributes:nil error:nil];
            if (ap_run_tool(@"/usr/bin/hdiutil", @[@"attach", @"-nobrowse", @"-readonly", @"-mountpoint", mntDir, dmgFile]) == 0) {
                for (NSString *item in [fm contentsOfDirectoryAtPath:mntDir error:nil]) {
                    if ([item hasSuffix:@".app"]) {
                        NSString *dstApp = [extractDir stringByAppendingPathComponent:@"PixCape.app"];
                        if (ap_run_tool(@"/usr/bin/ditto", @[[mntDir stringByAppendingPathComponent:item], dstApp]) == 0) {
                            newAppPath = dstApp;
                        }
                        break;
                    }
                }
                ap_run_tool(@"/usr/bin/hdiutil", @[@"detach", mntDir, @"-force"]);
            }
        }

        if (!newAppPath || ![fm fileExistsAtPath:[newAppPath stringByAppendingPathComponent:@"Contents/Info.plist"]]) {
            [fm removeItemAtPath:stageDir error:nil];
            ap_write_msg(out_msg, out_msg_len, @"解压新版本应用包失败");
            return -6;
        }

        // Strip any extended quarantine attributes before replacing
        ap_run_tool(@"/usr/bin/xattr", @[@"-cr", newAppPath]);

        // Launch detached atomic replacement & auto-relaunch script via env vars (zero shell injection)
        NSTask *relauncher = [[NSTask alloc] init];
        relauncher.launchPath = @"/bin/sh";
        relauncher.arguments = @[@"-c", @"sleep 0.6; rm -rf \"$PC_TARGET_APP\" && mv \"$PC_NEW_APP\" \"$PC_TARGET_APP\" && /usr/bin/xattr -cr \"$PC_TARGET_APP\" >/dev/null 2>&1; /usr/bin/touch \"$PC_TARGET_APP\" >/dev/null 2>&1; /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f \"$PC_TARGET_APP\" >/dev/null 2>&1; /usr/bin/open \"$PC_TARGET_APP\"; rm -rf \"$PC_STAGE_DIR\""];
        NSMutableDictionary *env = [[[NSProcessInfo processInfo] environment] mutableCopy];
        env[@"PC_TARGET_APP"] = targetAppPath;
        env[@"PC_NEW_APP"] = newAppPath;
        env[@"PC_STAGE_DIR"] = stageDir;
        relauncher.environment = env;
        @try {
            [relauncher launch];
        } @catch (NSException *ex) {
            (void)ex;
            ap_write_msg(out_msg, out_msg_len, @"启动自更新替换进程失败");
            return -7;
        }

        ap_write_msg(out_msg, out_msg_len, @"新版本已准备就绪，正在自动替换并重启 PixCape...");
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(180 * NSEC_PER_MSEC)), dispatch_get_main_queue(), ^{
            [NSApp terminate:nil];
        });
        return 0;
    }
}
