#import <AppKit/AppKit.h>
#import <CoreGraphics/CoreGraphics.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>

// Sets the macOS Dock and Cmd+Tab application icon from a tightly packed
// straight RGBA8 pixel buffer (e.g. rendered from our embedded SVG via pkg/svg).
void bmd_set_app_icon_rgba(const uint8_t *rgba, size_t len, uint32_t w, uint32_t h) {
    if (!rgba || w == 0u || h == 0u || w > 4096u || h > 4096u) return;
    size_t expected = (size_t)w * (size_t)h * 4u;
    if (len < expected) return;

    @autoreleasepool {
        NSApplication *app = [NSApplication sharedApplication];
        if (!app) return;

        NSBitmapImageRep *rep = [[NSBitmapImageRep alloc]
            initWithBitmapDataPlanes:NULL
                          pixelsWide:(NSInteger)w
                          pixelsHigh:(NSInteger)h
                       bitsPerSample:8
                     samplesPerPixel:4
                            hasAlpha:YES
                            isPlanar:NO
                      colorSpaceName:NSCalibratedRGBColorSpace
                        bitmapFormat:NSBitmapFormatAlphaNonpremultiplied
                         bytesPerRow:(NSInteger)w * 4
                        bitsPerPixel:32];
        if (!rep) return;

        unsigned char *dst = [rep bitmapData];
        if (!dst) return;
        memcpy(dst, rgba, expected);

        NSImage *img = [[NSImage alloc] initWithSize:NSMakeSize((CGFloat)w, (CGFloat)h)];
        [img addRepresentation:rep];
        [app setApplicationIconImage:img];
    }
}
