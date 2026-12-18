// tc_anim.c — Native C-Animations-Engine für TWEAK / CONTROL
// Rendert ein framegenaues Splash-Overlay direkt über das Hauptfenster
// (GDI, keine Abhängigkeiten). Build via build_native_c.bat / CMake.
#include <windows.h>

static BOOL g_running = FALSE;
static HANDLE g_thread = NULL;
static HWND g_target = NULL;
static DWORD g_duration = 1400;
static volatile double g_progress = 0.0;

typedef struct {
    double r, g, b;
} rgb;

static rgb lerp(rgb a, rgb b, double t) {
    rgb out;
    out.r = a.r + (b.r - a.r) * t;
    out.g = a.g + (b.g - a.g) * t;
    out.b = a.b + (b.b - a.b) * t;
    return out;
}

static DWORD WINAPI anim_thread(LPVOID param) {
    (void)param;
    g_running = TRUE;
    RECT rect;
    if (!GetClientRect(g_target, &rect)) { g_running = FALSE; return 0; }

    WNDCLASSEXA wc = {0};
    wc.cbSize = sizeof(wc);
    wc.style = CS_HREDRAW | CS_VREDRAW;
    wc.lpfnWndProc = DefWindowProcA;
    wc.hInstance = GetModuleHandleA(NULL);
    wc.hCursor = LoadCursor(NULL, IDC_ARROW);
    wc.lpszClassName = "TC_ANIM_OVERLAY";
    RegisterClassExA(&wc);

    POINT origin = {0, 0};
    ClientToScreen(g_target, &origin);
    int w = rect.right - rect.left;
    int h = rect.bottom - rect.top;

    HWND overlay = CreateWindowExA(
        WS_EX_LAYERED | WS_EX_TOPMOST | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE,
        "TC_ANIM_OVERLAY", "", WS_POPUP,
        origin.x, origin.y, w, h, NULL, NULL, wc.hInstance, NULL);

    if (!overlay) { g_running = FALSE; return 0; }
    SetLayeredWindowAttributes(overlay, 0, 255, LWA_ALPHA);
    ShowWindow(overlay, SW_SHOWNOACTIVATE);

    rgb bg1 = {0.055, 0.063, 0.075};   // #0e1013
    rgb bg2 = {0.086, 0.102, 0.125};   // #161a21
    rgb accent = {0.961, 0.620, 0.043};// #f59e0b

    HDC screen = GetDC(NULL);
    int frames = 0;
    DWORD start = GetTickCount();

    while (g_running) {
        double t = (double)(GetTickCount() - start) / (double)g_duration;
        if (t > 1.0) t = 1.0;
        // ease-out cubic für weiches Ausklingen
        double eased = 1.0 - (1.0 - t) * (1.0 - t) * (1.0 - t);
        g_progress = eased;
        rgb bg = lerp(bg1, bg2, eased);
        int alpha = (int)(255.0 * (1.0 - eased * 0.85));
        SetLayeredWindowAttributes(overlay, 0, alpha, LWA_ALPHA);

        HDC mem = CreateCompatibleDC(screen);
        HBITMAP bmp = CreateCompatibleBitmap(screen, w, h);
        HBITMAP old = (HBITMAP)SelectObject(mem, bmp);

        HBRUSH bgbrush = CreateSolidBrush(RGB((int)(bg.r * 255), (int)(bg.g * 255), (int)(bg.b * 255)));
        RECT fill = {0, 0, w, h};
        FillRect(mem, &fill, bgbrush);
        DeleteObject(bgbrush);

        // Balken-Progress unten (Ladebalken im App-Design)
        int bar_h = 6;
        int margin = 80;
        int bar_w = w - margin * 2;
        int bar_y = h - 90;
        HBRUSH track = CreateSolidBrush(RGB(30, 35, 44));
        RECT track_r = {margin, bar_y, margin + bar_w, bar_y + bar_h};
        FillRect(mem, &track_r, track);
        DeleteObject(track);
        int filled = (int)(bar_w * eased);
        HBRUSH fillb = CreateSolidBrush(RGB((int)(accent.r * 255), (int)(accent.g * 255), (int)(accent.b * 255)));
        RECT fill_r = {margin, bar_y, margin + filled, bar_y + bar_h};
        FillRect(mem, &fill_r, fillb);
        DeleteObject(fillb);

        // pulsierender Logo-Punkt
        int cx = w / 2, cy = h / 2 - 40;
        double pulse = 18.0 + 6.0 * sin(t * 6.2831 * 2.0);
        HBRUSH dot = CreateSolidBrush(RGB((int)(accent.r * 255), (int)(accent.g * 255), (int)(accent.b * 255)));
        HBRUSH old_br = (HBRUSH)SelectObject(mem, dot);
        HPEN pen = CreatePen(PS_NULL, 0, 0);
        HPEN old_pen = (HPEN)SelectObject(mem, pen);
        Ellipse(mem, cx - (int)pulse, cy - (int)pulse, cx + (int)pulse, cy + (int)pulse);
        SelectObject(mem, old_br);
        SelectObject(mem, old_pen);
        DeleteObject(dot);
        DeleteObject(pen);

        SetLayeredWindowAttributes(overlay, 0, alpha, LWA_ALPHA);
        // Per-Pixel-Alpha nicht nötig; simple BitBlt reicht durch Layered-Fenster
        HDC overlay_dc = GetDC(overlay);
        BLENDFUNCTION bf = {AC_SRC_OVER, 0, 255, 0};
        POINT dst = {0, 0};
        SIZE size = {w, h};
        POINT src = {0, 0};
        UpdateLayeredWindow(overlay, screen, &dst, &size, mem, &src, 0, &bf, ULW_ALPHA);
        ReleaseDC(overlay, overlay_dc);

        SelectObject(mem, old);
        DeleteObject(bmp);
        DeleteDC(mem);

        frames++;
        Sleep(8); // ~120 FPS
        if (t >= 1.0) break;
    }

    ReleaseDC(NULL, screen);
    DestroyWindow(overlay);
    UnregisterClassA("TC_ANIM_OVERLAY", wc.hInstance);
    g_running = FALSE;
    return 0;
}

__declspec(dllexport) void __stdcall tc_anim_start(HWND target, int duration_ms) {
    if (g_running || !target) return;
    g_target = target;
    g_duration = duration_ms > 100 ? duration_ms : 100;
    g_thread = CreateThread(NULL, 0, anim_thread, NULL, 0, NULL);
}

__declspec(dllexport) void __stdcall tc_anim_stop(void) {
    g_running = FALSE;
    if (g_thread) {
        WaitForSingleObject(g_thread, 2500);
        CloseHandle(g_thread);
        g_thread = NULL;
    }
}

__declspec(dllexport) void __stdcall tc_anim_set_progress(double value) {
    if (value < 0.0) value = 0.0;
    if (value > 1.0) value = 1.0;
    g_progress = value;
}

BOOL WINAPI DllMain(HINSTANCE hinst, DWORD reason, LPVOID reserved) {
    (void)hinst; (void)reserved;
    if (reason == DLL_PROCESS_DETACH) {
        g_running = FALSE;
    }
    return TRUE;
}
