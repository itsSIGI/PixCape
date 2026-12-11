#import <Foundation/Foundation.h>
#include "cgs_cursor_bridge.h"

static NSString *default_state_dir(void) {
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

static NSString *resolve_sprites_dir(const char *argv0) {
    NSString *exePath = [[NSString stringWithUTF8String:argv0] stringByResolvingSymlinksInPath];
    NSString *macOSDir = [exePath stringByDeletingLastPathComponent];
    NSString *bundleSprites = [[macOSDir stringByDeletingLastPathComponent] stringByAppendingPathComponent:@"Resources/sprites"];
    if ([[NSFileManager defaultManager] fileExistsAtPath:bundleSprites]) return bundleSprites;
    NSString *cwdSprites = [[[NSFileManager defaultManager] currentDirectoryPath] stringByAppendingPathComponent:@"sprites"];
    return cwdSprites;
}

int main(int argc, const char * argv[]) {
    @autoreleasepool {
        NSString *stateDir = default_state_dir();
        NSString *spritesDir = resolve_sprites_dir(argv[0]);
        if (argc < 2) {
            printf("PixCape (披风指针) macOS Native CLI\n");
            printf("Usage:\n");
            printf("  pixcape-cli apply <theme_id> [pt_size=40]\n");
            printf("  pixcape-cli restore\n");
            printf("  pixcape-cli backup-check\n");
            printf("  pixcape-cli list\n");
            return 0;
        }

        NSString *cmd = [NSString stringWithUTF8String:argv[1]];
        char msg[512] = {0};

        if ([cmd isEqualToString:@"backup-check"]) {
            NSString *bdir = [stateDir stringByAppendingPathComponent:@"factory-backup"];
            int rc = ap_macos_backup_factory_cursors([bdir UTF8String]);
            printf("backup-check rc=%d dir=%s\n", rc, [bdir UTF8String]);
            return rc == 0 ? 0 : 1;
        } else if ([cmd isEqualToString:@"apply"]) {
            if (argc < 3) {
                fprintf(stderr, "Missing theme_id (e.g. clawd, qwen_capy, qwen_logo, minimax, hailuo, gemini)\n");
                return 1;
            }
            double sz = (argc >= 4) ? atof(argv[3]) : 40.0;
            int rc = ap_macos_apply_theme([spritesDir UTF8String], argv[2], sz, [stateDir UTF8String], msg, sizeof(msg));
            printf("%s\n", msg);
            return rc == 0 ? 0 : 1;
        } else if ([cmd isEqualToString:@"restore"]) {
            int rc = ap_macos_restore_defaults([stateDir UTF8String], msg, sizeof(msg));
            printf("%s\n", msg);
            return rc == 0 ? 0 : 1;
        } else if ([cmd isEqualToString:@"list"]) {
            NSData *d = [NSData dataWithContentsOfFile:[spritesDir stringByAppendingPathComponent:@"manifest.json"]];
            if (d) {
                NSDictionary *m = [NSJSONSerialization JSONObjectWithData:d options:0 error:nil];
                for (NSDictionary *it in m[@"mascots"]) {
                    printf("%-14s  %-10s  %-10s  %s (%s)\n",
                           [it[@"id"] UTF8String],
                           [(it[@"pack"] ?: @"ai_icons") UTF8String],
                           [it[@"series"] UTF8String],
                           [it[@"name"] UTF8String],
                           [it[@"cn_name"] UTF8String]);
                }
            }
            return 0;
        }
        fprintf(stderr, "Unknown command: %s\n", argv[1]);
        return 1;
    }
}
