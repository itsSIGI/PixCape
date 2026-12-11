#import <Foundation/Foundation.h>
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
        @"com.apple.cursor.11",
        @"com.apple.cursor.12",
        @"com.apple.cursor.7",
        @"com.apple.coregraphics.Crosshair",
        @"com.apple.cursor.28",
        @"com.apple.cursor.17",
        @"com.apple.cursor.18",
        @"com.apple.cursor.23",
        @"com.apple.cursor.19",
        @"com.apple.cursor.24",
        @"com.apple.cursor.33",
        @"com.apple.cursor.35",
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
        @"grab":        @[@"com.apple.cursor.11"],
        @"grabbing":    @[@"com.apple.cursor.12"],
        @"crosshair":   @[@"com.apple.cursor.7", @"com.apple.coregraphics.Crosshair"],
        @"ew_resize":   @[@"com.apple.cursor.28", @"com.apple.cursor.17", @"com.apple.cursor.18"],
        @"ns_resize":   @[@"com.apple.cursor.23", @"com.apple.cursor.19", @"com.apple.cursor.24"],
        @"nwse_resize": @[@"com.apple.cursor.33"],
        @"nesw_resize": @[@"com.apple.cursor.35"],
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
    return img; // caller CFReleases
}

static CGImageRef ap_load_cgimage_data(NSData *data) {
    CGImageSourceRef src = CGImageSourceCreateWithData((__bridge CFDataRef)data, NULL);
    if (!src) return NULL;
    CGImageRef img = CGImageSourceCreateImageAtIndex(src, 0, NULL);
    CFRelease(src);
    return img;
}

// Converts a horizontal 4-frame strip (e.g. 256x64) into a vertical 4-frame strip of (targetPx x targetPx*frameCount)
static CGImageRef ap_horizontal_to_vertical_strip(CGImageRef horiz, int frameCount, int targetPx) {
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

    CGContextSetInterpolationQuality(ctx, kCGInterpolationNone);
    CGContextClearRect(ctx, CGRectMake(0, 0, targetPx, totalH));

    // Note: CoreGraphics context Y=0 is bottom, so frame 0 (top of vertical strip) goes at top: y = totalH - targetPx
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
    return outImg; // caller releases
}

static void ap_write_msg(char *out_msg, int out_msg_len, NSString *s) {
    if (!out_msg || out_msg_len <= 0) return;
    const char *utf8 = [s UTF8String];
    if (!utf8) utf8 = "";
    snprintf(out_msg, (size_t)out_msg_len, "%s", utf8);
}

int ap_macos_backup_factory_cursors(const char *backup_dir_c) {
    @autoreleasepool {
        if (!backup_dir_c) return -1;
        NSString *bdir = [NSString stringWithUTF8String:backup_dir_c];
        NSString *manifestPath = [bdir stringByAppendingPathComponent:@"factory_manifest.plist"];
        NSFileManager *fm = [NSFileManager defaultManager];
        if ([fm fileExistsAtPath:manifestPath]) {
            return 0; // Pristine backup already captured
        }
        NSError *err = nil;
        [fm createDirectoryAtPath:bdir withIntermediateDirectories:YES attributes:nil error:&err];

        CGSConnectionID cid = CGSMainConnectionID();
        NSMutableDictionary *records = [NSMutableDictionary dictionary];

        for (NSString *ident in ap_all_macos_cursor_ids()) {
            CGSize sz = CGSizeZero;
            CGPoint hs = CGPointZero;
            NSUInteger fc = 0;
            CGFloat fd = 0;
            CFArrayRef imgs = NULL;
            CGError cgErr = CGSCopyRegisteredCursorImages(cid, [ident UTF8String], &sz, &hs, &fc, &fd, &imgs);
            if (cgErr == kCGErrorSuccess && imgs && CFArrayGetCount(imgs) > 0) {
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
                }
            }
            if (imgs) CFRelease(imgs);
        }

        if (records.count == 0) return -2;
        BOOL wrote = [records writeToFile:manifestPath atomically:YES];
        return wrote ? 0 : -3;
    }
}

static void ap_save_active_state(NSString *stateDir, NSString *themeId, double ptSize) {
    NSFileManager *fm = [NSFileManager defaultManager];
    [fm createDirectoryAtPath:stateDir withIntermediateDirectories:YES attributes:nil error:nil];
    NSDictionary *st = @{
        @"activeTheme": themeId ?: [NSNull null],
        @"cursorSize": @(ptSize),
        @"updatedAt": @([[NSDate date] timeIntervalSince1970])
    };
    NSData *jd = [NSJSONSerialization dataWithJSONObject:st options:NSJSONWritingPrettyPrinted error:nil];
    [jd writeToFile:[stateDir stringByAppendingPathComponent:@"state.json"] atomically:YES];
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

        // Ensure factory backup exists BEFORE overriding anything
        ap_macos_backup_factory_cursors([backupDir UTF8String]);

        NSString *manifestJsonPath = [spritesRoot stringByAppendingPathComponent:@"manifest.json"];
        NSData *mData = [NSData dataWithContentsOfFile:manifestJsonPath];
        if (!mData) {
            ap_write_msg(out_msg, out_msg_len, @"未找到 sprites/manifest.json");
            return -2;
        }
        NSDictionary *manifest = [NSJSONSerialization JSONObjectWithData:mData options:0 error:nil];
        NSMutableDictionary<NSString *, NSDictionary *> *roleSpecs = [NSMutableDictionary dictionary];
        for (NSDictionary *s in manifest[@"states"]) roleSpecs[s[@"id"]] = s;
        for (NSDictionary *s in manifest[@"extraOsStates"]) roleSpecs[s[@"id"]] = s;

        NSString *themeDir = [spritesRoot stringByAppendingPathComponent:themeId];
        CGSConnectionID cid = CGSMainConnectionID();
        NSDictionary<NSString *, NSArray<NSString *> *> *roleMap = ap_role_to_macos_ids();
        int appliedRoles = 0;

        for (NSString *roleId in roleMap) {
            NSDictionary *spec = roleSpecs[roleId];
            if (!spec) continue;
            NSString *strip2xPath = [themeDir stringByAppendingPathComponent:[NSString stringWithFormat:@"%@_strip_2x.png", roleId]];
            CGImageRef horiz = ap_load_cgimage_png(strip2xPath);
            if (!horiz) continue;

            int ptInt = (int)llround(target_pt_size);
            CGImageRef v1x = ap_horizontal_to_vertical_strip(horiz, 4, ptInt);
            CGImageRef v2x = ap_horizontal_to_vertical_strip(horiz, 4, ptInt * 2);
            CGImageRef v4x = ap_horizontal_to_vertical_strip(horiz, 4, ptInt * 4);
            CGImageRelease(horiz);

            if (!v1x || !v2x || !v4x) {
                if (v1x) CGImageRelease(v1x);
                if (v2x) CGImageRelease(v2x);
                if (v4x) CGImageRelease(v4x);
                continue;
            }

            const void *vals[3] = { v1x, v2x, v4x };
            CFArrayRef imgArr = CFArrayCreate(kCFAllocatorDefault, vals, 3, &kCFTypeArrayCallBacks);

            NSArray *hsArr = spec[@"hotspot"];
            double scaleRatio = target_pt_size / 32.0;
            CGPoint hs = CGPointMake([hsArr[0] doubleValue] * scaleRatio, [hsArr[1] doubleValue] * scaleRatio);
            CGSize csz = CGSizeMake(target_pt_size, target_pt_size);
            double fps = [spec[@"fps"] doubleValue];
            CGFloat frameDur = (CGFloat)(1.0 / (fps > 0.5 ? fps : 4.0));

            for (NSString *macId in roleMap[roleId]) {
                int seed = 0;
                CGSRegisterCursorWithImages(cid, [macId UTF8String], true, true, 4, imgArr, csz, hs, &seed, frameDur, 0);
            }

            CFRelease(imgArr);
            CGImageRelease(v1x);
            CGImageRelease(v2x);
            CGImageRelease(v4x);
            appliedRoles++;
        }

        if (appliedRoles == 0) {
            ap_write_msg(out_msg, out_msg_len, [NSString stringWithFormat:@"未找到主题资源：%@", themeId]);
            return -3;
        }

        ap_save_active_state(stateDir, themeId, target_pt_size);
        ap_write_msg(out_msg, out_msg_len, [NSString stringWithFormat:@"已在 macOS 全局激活主题 %@ (%d 组系统指针, %.0fpt)", themeId, appliedRoles, target_pt_size]);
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

        CGImageRef v1x = ap_horizontal_to_vertical_strip(srcImg, frames, ptInt);
        CGImageRef v2x = ap_horizontal_to_vertical_strip(srcImg, frames, ptInt * 2);
        CGImageRef v4x = ap_horizontal_to_vertical_strip(srcImg, frames, ptInt * 4);
        CGImageRelease(srcImg);

        if (!v1x || !v2x || !v4x) return -3;
        const void *vals[3] = { v1x, v2x, v4x };
        CFArrayRef imgArr = CFArrayCreate(kCFAllocatorDefault, vals, 3, &kCFTypeArrayCallBacks);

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
            CGSRegisterCursorWithImages(cid, [ident UTF8String], true, true, (NSUInteger)frames, imgArr, csz, hs, &seed, customDur, 0);
        }

        CFRelease(imgArr);
        CGImageRelease(v1x);
        CGImageRelease(v2x);
        CGImageRelease(v4x);

        NSString *tname = theme_name_c ? [NSString stringWithUTF8String:theme_name_c] : @"custom";
        ap_save_active_state(stateDir, [NSString stringWithFormat:@"custom:%@", tname], target_pt_size);
        ap_write_msg(out_msg, out_msg_len, [NSString stringWithFormat:@"已在 macOS 全局应用自定义指针「%@」", tname]);
        return 0;
    }
}

// Evenly resamples a vertical strip of `srcFrames` down to `outFrames` when WindowServer caps frameCount at 24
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
        if (!records || records.count == 0) {
            ap_write_msg(out_msg, out_msg_len, @"当前已是系统原厂默认指针（无需还原）");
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

        ap_save_active_state(stateDir, nil, 32.0);
        ap_write_msg(out_msg, out_msg_len, [NSString stringWithFormat:@"已无损还原 macOS 原厂默认指针 (%d 项系统光标)", restored]);
        return 0;
    }
}
