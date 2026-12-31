// Read only Wayland's idle/resumed notifications. No keyboard or pointer object.
#include <wayland-client.h>
#include <poll.h>
#include <string.h>
#include <errno.h>
#include <unistd.h>
#include "ext-idle.h"

struct state {
    struct wl_seat *seat;
    struct ext_idle_notifier_v1 *notifier;
    uint32_t seat_id, notifier_id;
    int gone;
};
static void global(void *data, struct wl_registry *reg, uint32_t id,
                   const char *name, uint32_t version) {
    struct state *s = data;
    if (!s->seat && !strcmp(name, wl_seat_interface.name)) {
        s->seat = wl_registry_bind(reg, id, &wl_seat_interface, 1);
        s->seat_id = id;
    } else if (!s->notifier && !strcmp(name, ext_idle_notifier_v1_interface.name)) {
        s->notifier = wl_registry_bind(reg, id, &ext_idle_notifier_v1_interface, version > 1 ? 2 : 1);
        s->notifier_id = id;
    }
}
static void removed(void *data, struct wl_registry *reg, uint32_t id) {
    (void)reg;
    struct state *s = data;
    if (id == s->seat_id || id == s->notifier_id) s->gone = 1;
}
static void idled(void *data, struct ext_idle_notification_v1 *n) {
    (void)data;(void)n;
    if (write(STDOUT_FILENO, "I", 1) != 1) _exit(1);
}
static void resumed(void *data, struct ext_idle_notification_v1 *n) {
    (void)data;(void)n;
    if (write(STDOUT_FILENO, "A", 1) != 1) _exit(1);
}
static const struct wl_registry_listener registry_listener = {global, removed};
static const struct ext_idle_notification_v1_listener idle_listener = {idled,resumed};
int main(void) {
    struct state s = {0};
    struct wl_display *display = wl_display_connect(NULL);
    if (!display) return 1;
    struct wl_registry *registry = wl_display_get_registry(display);
    if (!registry || wl_registry_add_listener(registry, &registry_listener, &s) < 0) return 1;
    if (wl_display_roundtrip(display) < 0 || s.gone || !s.seat || !s.notifier) return 2;
    struct ext_idle_notification_v1 *n = ext_idle_notifier_v1_get_version(s.notifier) >= 2 ?
        ext_idle_notifier_v1_get_input_idle_notification(s.notifier, 850, s.seat) :
        ext_idle_notifier_v1_get_idle_notification(s.notifier, 850, s.seat);
    if (!n || ext_idle_notification_v1_add_listener(n, &idle_listener, &s) < 0) return 3;
    if (wl_display_roundtrip(display) < 0) return 4;
    // Single-threaded display. If the parent exits, the pipe's reader closes.
    struct pollfd fds[] = {{wl_display_get_fd(display), POLLIN, 0},{STDOUT_FILENO,0,0}};
    while (!s.gone) {
        fds[0].events = POLLIN;
        if (wl_display_flush(display) < 0) {
            if (errno != EAGAIN) break;
            fds[0].events |= POLLOUT;
        }
        if (poll(fds,2,-1) < 0) { if(errno == EINTR) continue; break; }
        if (fds[1].revents || (fds[0].revents & (POLLERR|POLLHUP|POLLNVAL))) break;
        if ((fds[0].revents & POLLIN) && wl_display_dispatch(display) < 0) break;
    }
    wl_display_disconnect(display);
    return 0;
}
