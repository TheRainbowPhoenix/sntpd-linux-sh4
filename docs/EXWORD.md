# Ex-word Linux (DP5/DP6)

The external package is a static big-endian SH4A no-FPU Linux executable
built with the same musl toolchain as exword-DP5-6-linux. It is not a
kernel module, does not require rebuilding Linux, and occupies no process
memory until invoked. Copy SNTPD.BIN to the executable apps partition
(e.g. DP5X11/SNTPD.BIN, visible as /apps/dp5x11/sntpd.bin).

    /apps/dp5x11/sntpd.bin --query 192.168.77.1
    /apps/dp5x11/sntpd.bin --once 192.168.77.1

Query validates a real UDP response without setting time. Once sets
CLOCK_REALTIME to the validated transmit timestamp, prints SNTP SYNC OK
and exits; root/CAP_SYS_TIME required. It checks matching origin,
version, server mode, synchronization, stratum and nonzero timestamps.
The response deadline is eight monotonic seconds after sending.
Use a numeric address when DNS is unavailable. NTP is unauthenticated;
use a trusted server or isolated host gateway. Time step accuracy is
limited by transport latency. The guest hardware RTC is not written.

Optional continuous client: sntpd.bin -n -p 0 SERVER (existing upstream
phase-lock mode, not the recommended first sync from an incorrect date).
The upstream server is not started by --once or --query. Do not expose
its limited local-clock server to the Internet.

The Ex-word GitHub Actions workflow produces SNTPD.BIN, ELF verification,
license and checksum separately from the kernel. Packet timestamps use
the POSIX time API instead of the legacy SIOCGSTAMP ABI.
