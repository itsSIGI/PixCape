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
@property (nonatomic, copy) NSString *spritesRoot;
@property (nonatomic, copy) NSString *stateDir;
@property (nonatomic, copy) NSString *activeTheme;
@property (nonatomic, assign) double cursorSize;
@end

@implementation PCAppDelegate

- (void)applicationDidFinishLaunching:(NSNotification *)notification {
    NSBundle *bundle = [NSBundle mainBundle];
    NSString *resPath = [bundle resourcePath];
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

    [self setupMainMenu];
    [self setupStatusBarItem];
    [self setupMainWindowWithResourcePath:resPath];

    [NSApp activateIgnoringOtherApps:YES];
}

- (BOOL)applicationShouldHandleReopen:(NSApplication *)sender hasVisibleWindows:(BOOL)flag {
    if (!flag && self.window) {
        [self.window makeKeyAndOrderFront:nil];
    }
    return YES;
}

- (BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication *)sender {
    return NO;
}

- (void)setupMainMenu {
    NSMenu *menubar = [[NSMenu alloc] init];
    NSMenuItem *appMenuItem = [[NSMenuItem alloc] init];
    [menubar addItem:appMenuItem];
    [NSApp setMainMenu:menubar];

    NSMenu *appMenu = [[NSMenu alloc] init];
    [appMenu addItemWithTitle:@"恢复 macOS 原厂默认指针" action:@selector(restoreAction:) keyEquivalent:@"r"];
    [appMenu addItem:[NSMenuItem separatorItem]];
    [appMenu addItemWithTitle:@"退出 PixCape" action:@selector(terminate:) keyEquivalent:@"q"];
    [appMenuItem setSubmenu:appMenu];
}

- (void)setupStatusBarItem {
    self.statusItem = [[NSStatusBar systemStatusBar] statusItemWithLength:NSVariableStatusItemLength];
    NSString *iconPath = [self.spritesRoot stringByAppendingPathComponent:@"clawd/default_strip_2x.png"];
    NSImage *stripImg = [[NSImage alloc] initWithContentsOfFile:iconPath];
    if (stripImg) {
        NSImage *small = [[NSImage alloc] initWithSize:NSMakeSize(18, 18)];
        [small lockFocus];
        [[NSGraphicsContext currentContext] setImageInterpolation:NSImageInterpolationNone];
        [stripImg drawInRect:NSMakeRect(0, 0, 18, 18) fromRect:NSMakeRect(0, 0, 64, 64) operation:NSCompositingOperationSourceOver fraction:1.0];
        [small unlockFocus];
        self.statusItem.button.image = small;
    } else {
        self.statusItem.button.title = @"PC";
    }

    NSMenu *menu = [[NSMenu alloc] initWithTitle:@"PixCape"];
    [menu addItemWithTitle:@"打开 PixCape 披风指针主题中心" action:@selector(showWindowAction:) keyEquivalent:@""];
    [menu addItemWithTitle:@"恢复 macOS 原厂默认指针" action:@selector(restoreAction:) keyEquivalent:@"r"];
    [menu addItem:[NSMenuItem separatorItem]];

    NSData *mData = [NSData dataWithContentsOfFile:[self.spritesRoot stringByAppendingPathComponent:@"manifest.json"]];
    if (mData) {
        NSDictionary *manifest = [NSJSONSerialization JSONObjectWithData:mData options:0 error:nil];
        NSMenu *mascotMenu = [[NSMenu alloc] initWithTitle:@"AI & Agents · 萌宠与拟人系列"];
        NSMenu *symbolMenu = [[NSMenu alloc] initWithTitle:@"AI & Agents · 极简品牌几何系列"];

        for (NSDictionary *m in manifest[@"mascots"]) {
            NSString *title = [NSString stringWithFormat:@"%@ · %@ (%@)", m[@"name"], m[@"cn_name"], m[@"product"]];
            NSMenuItem *item = [[NSMenuItem alloc] initWithTitle:title action:@selector(menuThemePicked:) keyEquivalent:@""];
            item.representedObject = m[@"id"];
            item.target = self;
            if ([m[@"series"] isEqualToString:@"symbol"]) {
                [symbolMenu addItem:item];
            } else {
                [mascotMenu addItem:item];
            }
        }

        NSMenuItem *mRoot = [[NSMenuItem alloc] initWithTitle:@"AI 首发包 · 萌宠与拟人系列 (14 款)" action:nil keyEquivalent:@""];
        mRoot.submenu = mascotMenu;
        [menu addItem:mRoot];

        NSMenuItem *sRoot = [[NSMenuItem alloc] initWithTitle:@"AI 首发包 · 极简品牌几何系列 (8 款)" action:nil keyEquivalent:@""];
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
    self.window.title = @"PixCape 披风指针 — 跨平台动态鼠标指针主题中心";
    self.window.appearance = [NSAppearance appearanceNamed:NSAppearanceNameDarkAqua];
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
    [self.window makeKeyAndOrderFront:nil];
    [NSApp activateIgnoringOtherApps:YES];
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
        @"nativeSupported": @YES
    };
    NSData *jd = [NSJSONSerialization dataWithJSONObject:payload options:0 error:nil];
    NSString *jsStr = [[NSString alloc] initWithData:jd encoding:NSUTF8StringEncoding];
    NSString *script = [NSString stringWithFormat:@"window.__onPixCapeMenuChanged && window.__onPixCapeMenuChanged(%@);", jsStr];
    [self.webView evaluateJavaScript:script completionHandler:nil];
}

- (void)replyToWebId:(NSString *)cbId payload:(NSDictionary *)payload {
    if (!cbId) return;
    NSData *jd = [NSJSONSerialization dataWithJSONObject:payload options:0 error:nil];
    NSString *jsStr = [[NSString alloc] initWithData:jd encoding:NSUTF8StringEncoding];
    NSString *script = [NSString stringWithFormat:@"window.__onPixCapeNativeReply && window.__onPixCapeNativeReply(%@, %@);",
                        [NSString stringWithFormat:@"\"%@\"", cbId], jsStr];
    [self.webView evaluateJavaScript:script completionHandler:nil];
}

- (void)userContentController:(WKUserContentController *)userContentController didReceiveScriptMessage:(WKScriptMessage *)message {
    if (![message.body isKindOfClass:[NSDictionary class]]) return;
    NSDictionary *body = (NSDictionary *)message.body;
    NSString *cbId = body[@"id"];
    NSString *action = body[@"action"];

    if ([action isEqualToString:@"get_system_status"]) {
        [self replyToWebId:cbId payload:@{
            @"platform": @"macos",
            @"activeTheme": self.activeTheme ?: [NSNull null],
            @"cursorSize": @(self.cursorSize),
            @"nativeSupported": @YES
        }];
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
            @"cursorSize": @(sz)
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
            @"activeTheme": [NSNull null]
        }];
    }
}

@end

int main(int argc, const char * argv[]) {
    @autoreleasepool {
        NSApplication *app = [NSApplication sharedApplication];
        [app setActivationPolicy:NSApplicationActivationPolicyRegular];
        PCAppDelegate *del = [[PCAppDelegate alloc] init];
        [app setDelegate:del];
        [app run];
    }
    return 0;
}
