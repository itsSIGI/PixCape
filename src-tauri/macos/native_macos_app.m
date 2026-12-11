#import <Cocoa/Cocoa.h>
#import <WebKit/WebKit.h>
#include "cgs_cursor_bridge.h"

static NSString *pc_ensure_state_dir(void) {
    NSArray<NSString *> *appSupport = NSSearchPathForDirectoriesInDomains(NSApplicationSupportDirectory, NSUserDomainMask, YES);
    NSString *base = appSupport.firstObject;
    NSString *stateDir = [base stringByAppendingPathComponent:@"PixCape"];
    NSFileManager *fm = [NSFileManager defaultManager];
    [fm createDirectoryAtPath:stateDir withIntermediateDirectories:YES attributes:nil error:nil];

    NSString *newBackup = [stateDir stringByAppendingPathComponent:@"factory-backup"];
    NSString *legacyBackup = [[base stringByAppendingPathComponent:@"AgentPointers"] stringByAppendingPathComponent:@"factory-backup"];
    if (![fm fileExistsAtPath:[newBackup stringByAppendingPathComponent:@"factory_manifest.plist"]] &&
        [fm fileExistsAtPath:[legacyBackup stringByAppendingPathComponent:@"factory_manifest.plist"]]) {
        [fm copyItemAtPath:legacyBackup toPath:newBackup error:nil];
    }
    return stateDir;
}

@interface PCAppDelegate : NSObject <NSApplicationDelegate, WKScriptMessageHandler, NSWindowDelegate>
@property (nonatomic, strong) NSWindow *window;
@property (nonatomic, strong) WKWebView *webView;
@property (nonatomic, strong) NSStatusItem *statusItem;
@property (nonatomic, strong) NSMenuItem *liveFxMenuItem;
@property (nonatomic, copy) NSString *resourcePath;
@property (nonatomic, copy) NSString *spritesRoot;
@property (nonatomic, copy) NSString *stateDir;
@property (nonatomic, copy) NSString *activeTheme;
@property (nonatomic, assign) double cursorSize;
@end

@implementation PCAppDelegate

- (void)applicationDidFinishLaunching:(NSNotification *)notification {
    (void)notification;
    NSBundle *bundle = [NSBundle mainBundle];
    NSString *resPath = [bundle resourcePath];
    self.resourcePath = resPath;
    self.spritesRoot = [resPath stringByAppendingPathComponent:@"sprites"];
    self.stateDir = pc_ensure_state_dir();

    self.cursorSize = 40.0;
    NSData *stData = [NSData dataWithContentsOfFile:[self.stateDir stringByAppendingPathComponent:@"state.json"]];
    if (stData) {
        NSDictionary *st = [NSJSONSerialization JSONObjectWithData:stData options:0 error:nil];
        if ([st[@"activeTheme"] isKindOfClass:[NSString class]]) {
            self.activeTheme = st[@"activeTheme"];
        }
        if (st[@"cursorSize"]) {
            self.cursorSize = [st[@"cursorSize"] doubleValue];
        }
    }

    NSString *backupDir = [self.stateDir stringByAppendingPathComponent:@"factory-backup"];
    ap_macos_backup_factory_cursors([backupDir UTF8String]);
    ap_macos_start_live_fx_daemon([self.spritesRoot UTF8String], [self.stateDir UTF8String]);

    [self setupMainMenu];
    [self setupStatusBarItem];
    [self setupMainWindowWithResourcePath:resPath];

    [NSApp activateIgnoringOtherApps:YES];
}

- (BOOL)applicationShouldHandleReopen:(NSApplication *)sender hasVisibleWindows:(BOOL)flag {
    (void)sender;
    (void)flag;
    // Always restore & focus `self.window` regardless of `flag`, because clicking the Dock icon
    // triggers `PCPixelSparkController`'s transparent spark overlay NSWindow (`flag == YES`)!
    [self showWindowAction:nil];
    return YES;
}

- (BOOL)windowShouldClose:(NSWindow *)sender {
    ap_macos_set_feel_stage_hover(false);
    [sender orderOut:nil];
    return NO;
}

- (BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication *)sender {
    (void)sender;
    return NO;
}

- (void)setupMainMenu {
    NSMenu *menubar = [[NSMenu alloc] init];
    NSMenuItem *appMenuItem = [[NSMenuItem alloc] init];
    [menubar addItem:appMenuItem];

    NSMenu *appMenu = [[NSMenu alloc] init];
    [appMenu addItemWithTitle:@"打开 PixCape 主界面" action:@selector(showWindowAction:) keyEquivalent:@"0"];
    [appMenu addItemWithTitle:@"恢复 macOS 原厂默认指针" action:@selector(restoreAction:) keyEquivalent:@"r"];
    [appMenu addItem:[NSMenuItem separatorItem]];
    [appMenu addItemWithTitle:@"关闭窗口（后台保留特效）" action:@selector(performClose:) keyEquivalent:@"w"];
    [appMenu addItemWithTitle:@"退出 PixCape" action:@selector(terminate:) keyEquivalent:@"q"];
    [appMenuItem setSubmenu:appMenu];
    [NSApp setMainMenu:menubar];
}

- (void)setupStatusBarItem {
    self.statusItem = [[NSStatusBar systemStatusBar] statusItemWithLength:NSVariableStatusItemLength];
    NSImage *templateIcon = [[NSImage alloc] initWithSize:NSMakeSize(18, 18)];
    [templateIcon lockFocus];
    [[NSColor blackColor] set];
    NSBezierPath *arrow = [NSBezierPath bezierPath];
    [arrow moveToPoint:NSMakePoint(3.0, 15.0)];
    [arrow lineToPoint:NSMakePoint(14.0, 10.2)];
    [arrow lineToPoint:NSMakePoint(9.2, 8.6)];
    [arrow lineToPoint:NSMakePoint(7.4, 3.8)];
    [arrow closePath];
    [arrow fill];
    NSRectFill(NSMakeRect(10.5, 4.0, 2.6, 2.6));
    NSRectFill(NSMakeRect(13.6, 2.2, 2.4, 2.4));
    [templateIcon unlockFocus];
    [templateIcon setTemplate:YES];
    self.statusItem.button.image = templateIcon;

    NSMenu *menu = [[NSMenu alloc] initWithTitle:@"PixCape"];
    [menu addItemWithTitle:@"打开 PixCape 主题中心" action:@selector(showWindowAction:) keyEquivalent:@""];
    [menu addItemWithTitle:@"检查版本更新与同步云端主题" action:@selector(menuCheckUpdatesAction:) keyEquivalent:@"u"];

    NSMenuItem *fxItem = [[NSMenuItem alloc] initWithTitle:@"全局点击爆点与 4 秒休眠特效" action:@selector(toggleLiveFxAction:) keyEquivalent:@""];
    fxItem.target = self;
    fxItem.state = ap_macos_get_live_fx_enabled() ? NSControlStateValueOn : NSControlStateValueOff;
    self.liveFxMenuItem = fxItem;
    [menu addItem:fxItem];

    [menu addItemWithTitle:@"恢复 macOS 原厂默认指针" action:@selector(restoreAction:) keyEquivalent:@"r"];
    [menu addItem:[NSMenuItem separatorItem]];

    NSData *mData = [NSData dataWithContentsOfFile:[self.spritesRoot stringByAppendingPathComponent:@"manifest.json"]];
    if (mData) {
        NSDictionary *manifest = [NSJSONSerialization JSONObjectWithData:mData options:0 error:nil];
        NSMenu *trendyMenu = [[NSMenu alloc] initWithTitle:@"热门 IP"];
        NSMenu *mascotMenu = [[NSMenu alloc] initWithTitle:@"AI 形象"];
        NSMenu *symbolMenu = [[NSMenu alloc] initWithTitle:@"品牌图标"];
        NSString *lastTrendyGroup = nil;

        for (NSDictionary *m in manifest[@"mascots"]) {
            NSString *title = [NSString stringWithFormat:@"%@ · %@ (%@)", m[@"name"], m[@"cn_name"], m[@"product"]];
            NSMenuItem *item = [[NSMenuItem alloc] initWithTitle:title action:@selector(menuThemePicked:) keyEquivalent:@""];
            item.representedObject = m[@"id"];
            item.target = self;
            if ([m[@"pack"] isEqualToString:@"trendy_ip"]) {
                NSString *grp = m[@"group"] ?: @"";
                if (lastTrendyGroup && ![lastTrendyGroup isEqualToString:grp]) {
                    [trendyMenu addItem:[NSMenuItem separatorItem]];
                }
                lastTrendyGroup = grp;
                [trendyMenu addItem:item];
            } else if ([m[@"series"] isEqualToString:@"symbol"]) {
                [symbolMenu addItem:item];
            } else {
                [mascotMenu addItem:item];
            }
        }

        NSInteger trendyCount = 0;
        for (NSMenuItem *it in trendyMenu.itemArray) {
            if (!it.isSeparatorItem) trendyCount++;
        }
        if (trendyCount > 0) {
            NSMenuItem *tRoot = [[NSMenuItem alloc] initWithTitle:[NSString stringWithFormat:@"热门 IP (%ld 款)", (long)trendyCount] action:nil keyEquivalent:@""];
            tRoot.submenu = trendyMenu;
            [menu addItem:tRoot];
        }

        NSMenuItem *mRoot = [[NSMenuItem alloc] initWithTitle:[NSString stringWithFormat:@"AI 形象 (%ld 款)", (long)mascotMenu.numberOfItems] action:nil keyEquivalent:@""];
        mRoot.submenu = mascotMenu;
        [menu addItem:mRoot];

        NSMenuItem *sRoot = [[NSMenuItem alloc] initWithTitle:[NSString stringWithFormat:@"品牌图标 (%ld 款)", (long)symbolMenu.numberOfItems] action:nil keyEquivalent:@""];
        sRoot.submenu = symbolMenu;
        [menu addItem:sRoot];
    }

    [menu addItem:[NSMenuItem separatorItem]];
    [menu addItemWithTitle:@"退出 PixCape" action:@selector(terminate:) keyEquivalent:@"q"];
    self.statusItem.menu = menu;
}

- (void)setupMainWindowWithResourcePath:(NSString *)resPath {
    NSRect frame = NSMakeRect(0, 0, 1360, 860);
    NSUInteger style = NSWindowStyleMaskTitled | NSWindowStyleMaskClosable | NSWindowStyleMaskMiniaturizable | NSWindowStyleMaskResizable;
    self.window = [[NSWindow alloc] initWithContentRect:frame styleMask:style backing:NSBackingStoreBuffered defer:NO];
    [self.window setReleasedWhenClosed:NO];
    self.window.title = @"PixCape";
    self.window.delegate = self;
    [self.window center];

    WKWebViewConfiguration *cfg = [[WKWebViewConfiguration alloc] init];
    [cfg.userContentController addScriptMessageHandler:self name:@"pixCape"];

    self.webView = [[WKWebView alloc] initWithFrame:frame configuration:cfg];
    self.webView.autoresizingMask = NSViewWidthSizable | NSViewHeightSizable;
    [self.window setContentView:self.webView];

    NSString *htmlPath = [resPath stringByAppendingPathComponent:@"index.html"];
    NSURL *htmlURL = [NSURL fileURLWithPath:htmlPath];
    [self.webView loadFileURL:htmlURL allowingReadAccessToURL:[NSURL fileURLWithPath:resPath]];
    [self.window makeKeyAndOrderFront:nil];
}

- (void)showWindowAction:(id)sender {
    (void)sender;
    if (!self.window && self.resourcePath) {
        [self setupMainWindowWithResourcePath:self.resourcePath];
    }
    if ([self.window isMiniaturized]) {
        [self.window deminiaturize:nil];
    }
    [self.window makeKeyAndOrderFront:nil];
    [NSApp activateIgnoringOtherApps:YES];
}

- (void)menuCheckUpdatesAction:(id)sender {
    [self showWindowAction:sender];
    [self.webView evaluateJavaScript:@"window.__triggerPixCapeUpdateCheck && window.__triggerPixCapeUpdateCheck();" completionHandler:nil];
}

- (void)toggleLiveFxAction:(id)sender {
    (void)sender;
    bool next = !ap_macos_get_live_fx_enabled();
    ap_macos_set_live_fx_enabled(next, [self.stateDir UTF8String]);
    if (self.liveFxMenuItem) {
        self.liveFxMenuItem.state = next ? NSControlStateValueOn : NSControlStateValueOff;
    }
    [self notifyWebStatusChanged];
}

- (void)menuThemePicked:(NSMenuItem *)sender {
    NSString *tid = sender.representedObject;
    if (!tid) return;
    char msg[512] = {0};
    int rc = ap_macos_apply_theme([self.spritesRoot UTF8String], [tid UTF8String], self.cursorSize, [self.stateDir UTF8String], msg, sizeof(msg));
    if (rc == 0) {
        self.activeTheme = tid;
        [self notifyWebStatusChanged];
    }
}

- (void)restoreAction:(id)sender {
    (void)sender;
    char msg[512] = {0};
    int rc = ap_macos_restore_defaults([self.stateDir UTF8String], msg, sizeof(msg));
    if (rc == 0) {
        self.activeTheme = nil;
        [self notifyWebStatusChanged];
    }
}

- (void)notifyWebStatusChanged {
    NSDictionary *payload = @{
        @"platform": @"macos",
        @"activeTheme": self.activeTheme ?: [NSNull null],
        @"cursorSize": @(self.cursorSize),
        @"liveFxEnabled": @(ap_macos_get_live_fx_enabled()),
        @"nativeSupported": @YES
    };
    NSData *jd = [NSJSONSerialization dataWithJSONObject:payload options:0 error:nil];
    NSString *jsStr = [[NSString alloc] initWithData:jd encoding:NSUTF8StringEncoding];
    NSString *script = [NSString stringWithFormat:@"window.__onPixCapeMenuChanged && window.__onPixCapeMenuChanged(%@);", jsStr];
    [self.webView evaluateJavaScript:script completionHandler:nil];
}

- (void)replyToWebId:(NSString *)cbId payload:(NSDictionary *)payload {
    if (!cbId || cbId.length == 0) return;
    NSData *jd = [NSJSONSerialization dataWithJSONObject:payload options:0 error:nil];
    NSString *jsStr = [[NSString alloc] initWithData:jd encoding:NSUTF8StringEncoding];
    NSString *script = [NSString stringWithFormat:@"window.__onPixCapeNativeReply && window.__onPixCapeNativeReply(%@, %@);",
                        [NSString stringWithFormat:@"\"%@\"", cbId], jsStr];
    [self.webView evaluateJavaScript:script completionHandler:nil];
}

- (void)userContentController:(WKUserContentController *)userContentController didReceiveScriptMessage:(WKScriptMessage *)message {
    (void)userContentController;
    if (![message.body isKindOfClass:[NSDictionary class]]) return;
    NSDictionary *body = (NSDictionary *)message.body;
    NSString *cbId = body[@"id"];
    NSString *action = body[@"action"];

    if ([action isEqualToString:@"get_system_status"]) {
        NSString *ver = [[NSBundle mainBundle] objectForInfoDictionaryKey:@"CFBundleShortVersionString"] ?: @"0.2.0";
        [self replyToWebId:cbId payload:@{
            @"platform": @"macos",
            @"version": ver,
            @"activeTheme": self.activeTheme ?: [NSNull null],
            @"cursorSize": @(self.cursorSize),
            @"liveFxEnabled": @(ap_macos_get_live_fx_enabled()),
            @"nativeSupported": @YES
        }];
    } else if ([action isEqualToString:@"get_ota_patch"]) {
        NSString *sr = self.spritesRoot;
        NSString *sd = self.stateDir;
        dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
            char *raw = ap_macos_load_local_ota_patch_json([sr UTF8String], [sd UTF8String]);
            NSData *d = raw ? [NSData dataWithBytes:raw length:strlen(raw)] : nil;
            ap_macos_free_str(raw);
            NSDictionary *obj = d ? [NSJSONSerialization JSONObjectWithData:d options:0 error:nil] : @{ @"hasPatch": @NO };
            dispatch_async(dispatch_get_main_queue(), ^{
                [self replyToWebId:cbId payload:obj ?: @{ @"hasPatch": @NO }];
            });
        });
    } else if ([action isEqualToString:@"check_for_updates"]) {
        NSString *ver = [[NSBundle mainBundle] objectForInfoDictionaryKey:@"CFBundleShortVersionString"] ?: @"0.2.0";
        NSString *sr = self.spritesRoot;
        NSString *sd = self.stateDir;
        dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
            char *raw = ap_macos_check_for_updates_json([ver UTF8String], [sr UTF8String], [sd UTF8String]);
            NSData *d = raw ? [NSData dataWithBytes:raw length:strlen(raw)] : nil;
            ap_macos_free_str(raw);
            NSDictionary *obj = d ? [NSJSONSerialization JSONObjectWithData:d options:0 error:nil] : @{ @"ok": @NO };
            dispatch_async(dispatch_get_main_queue(), ^{
                [self replyToWebId:cbId payload:obj ?: @{ @"ok": @NO }];
            });
        });
    } else if ([action isEqualToString:@"sync_ota_themes"]) {
        NSString *sr = self.spritesRoot;
        NSString *sd = self.stateDir;
        dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
            char *raw = ap_macos_sync_ota_themes_json([sr UTF8String], [sd UTF8String]);
            NSData *d = raw ? [NSData dataWithBytes:raw length:strlen(raw)] : nil;
            ap_macos_free_str(raw);
            NSDictionary *obj = d ? [NSJSONSerialization JSONObjectWithData:d options:0 error:nil] : @{ @"ok": @NO };
            dispatch_async(dispatch_get_main_queue(), ^{
                [self replyToWebId:cbId payload:obj ?: @{ @"ok": @NO }];
            });
        });
    } else if ([action isEqualToString:@"install_app_update"]) {
        NSString *dlUrl = body[@"downloadUrl"] ?: @"";
        dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
            char msg[512] = {0};
            int rc = ap_macos_install_app_update([dlUrl UTF8String], msg, sizeof(msg));
            NSString *mStr = [NSString stringWithUTF8String:msg] ?: @"";
            dispatch_async(dispatch_get_main_queue(), ^{
                [self replyToWebId:cbId payload:@{
                    @"ok": @(rc == 0),
                    @"message": mStr
                }];
            });
        });
    } else if ([action isEqualToString:@"apply_cursor_theme"]) {
        NSString *tid = body[@"themeId"] ?: @"clawd";
        double sz = body[@"cursorSize"] ? [body[@"cursorSize"] doubleValue] : 40.0;
        self.cursorSize = sz;
        char msg[512] = {0};
        int rc = ap_macos_apply_theme([self.spritesRoot UTF8String], [tid UTF8String], sz, [self.stateDir UTF8String], msg, sizeof(msg));
        if (rc == 0) self.activeTheme = tid;
        [self replyToWebId:cbId payload:@{
            @"ok": @(rc == 0),
            @"message": [NSString stringWithUTF8String:msg] ?: @"",
            @"activeTheme": self.activeTheme ?: [NSNull null],
            @"cursorSize": @(sz),
            @"liveFxEnabled": @(ap_macos_get_live_fx_enabled())
        }];
    } else if ([action isEqualToString:@"apply_custom_cursor"]) {
        NSString *name = body[@"name"] ?: @"MyCape";
        NSString *b64 = body[@"pngDataUrl"] ?: @"";
        double hx = body[@"hotX"] ? [body[@"hotX"] doubleValue] : 2.0;
        double hy = body[@"hotY"] ? [body[@"hotY"] doubleValue] : 2.0;
        double sz = body[@"cursorSize"] ? [body[@"cursorSize"] doubleValue] : 40.0;
        char msg[512] = {0};
        int rc = ap_macos_apply_custom_png_data_url([name UTF8String], [b64 UTF8String], hx, hy, sz, [self.stateDir UTF8String], msg, sizeof(msg));
        if (rc == 0) self.activeTheme = [NSString stringWithFormat:@"custom:%@", name];
        [self replyToWebId:cbId payload:@{
            @"ok": @(rc == 0),
            @"message": [NSString stringWithUTF8String:msg] ?: @""
        }];
    } else if ([action isEqualToString:@"restore_default_cursors"]) {
        char msg[512] = {0};
        int rc = ap_macos_restore_defaults([self.stateDir UTF8String], msg, sizeof(msg));
        if (rc == 0) self.activeTheme = nil;
        [self replyToWebId:cbId payload:@{
            @"ok": @(rc == 0),
            @"message": [NSString stringWithUTF8String:msg] ?: @"",
            @"activeTheme": [NSNull null],
            @"liveFxEnabled": @(ap_macos_get_live_fx_enabled())
        }];
    } else if ([action isEqualToString:@"set_live_fx_enabled"]) {
        BOOL en = body[@"enabled"] ? [body[@"enabled"] boolValue] : YES;
        ap_macos_set_live_fx_enabled(en ? true : false, [self.stateDir UTF8String]);
        if (self.liveFxMenuItem) {
            self.liveFxMenuItem.state = en ? NSControlStateValueOn : NSControlStateValueOff;
        }
        [self replyToWebId:cbId payload:@{
            @"ok": @YES,
            @"liveFxEnabled": @(en),
            @"message": en ? @"已开启全局点击爆点与 4 秒静止打盹特效" : @"已关闭全局点击与休眠特效"
        }];
    } else if ([action isEqualToString:@"set_feel_stage_hover"]) {
        BOOL hov = body[@"hovering"] ? [body[@"hovering"] boolValue] : NO;
        ap_macos_set_feel_stage_hover(hov ? true : false);
        [self replyToWebId:cbId payload:@{ @"ok": @YES }];
    } else if ([action isEqualToString:@"preview_cursor_role"]) {
        NSString *roleId = body[@"roleId"] ?: @"wait";
        double dur = body[@"durationSec"] ? [body[@"durationSec"] doubleValue] : 2.4;
        int rc = ap_macos_preview_role([roleId UTF8String], dur);
        [self replyToWebId:cbId payload:@{
            @"ok": @(rc == 0),
            @"message": (rc == 0)
                ? [NSString stringWithFormat:@"已在真实系统指针上临时激活「%@」动态帧 (%.1f 秒后自动归位)", roleId, dur]
                : @"请先应用一款内置指针主题后再预览系统状态"
        }];
    }
}

@end

int main(int argc, const char * argv[]) {
    (void)argc;
    (void)argv;
    @autoreleasepool {
        NSApplication *app = [NSApplication sharedApplication];
        [app setActivationPolicy:NSApplicationActivationPolicyRegular];
        PCAppDelegate *del = [[PCAppDelegate alloc] init];
        [app setDelegate:del];
        [app run];
    }
    return 0;
}
