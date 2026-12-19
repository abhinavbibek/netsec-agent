# cpu package energy from rapl + peak rss of this process and the ollama runner
import os, time
import psutil

RAPL = "/sys/class/powercap/intel-rapl:0"


class Meter:
    def __init__(self):
        try:
            self.max = int(open(f"{RAPL}/max_energy_range_uj").read())
            self.read()
            self.ok = True
        except (OSError, ValueError):
            self.ok = False
        self.idle_w = 0.0
        self.peak = 0

    def read(self):
        return int(open(f"{RAPL}/energy_uj").read())

    def joules(self, a, b):
        # counter wraps at max_energy_range_uj
        return ((b - a) % self.max) / 1e6

    def start(self):
        return (time.perf_counter(), self.read() if self.ok else None)

    def stop(self, t):
        dt = time.perf_counter() - t[0]
        j = self.joules(t[1], self.read()) if self.ok else None
        self.sample()
        return {"seconds": round(dt, 3), "joules": None if j is None else round(j, 3),
                "net_joules": None if j is None else round(max(j - self.idle_w * dt, 0), 3)}

    def calibrate(self, secs=10):
        # idle package power, subtracted to get energy attributable to the run
        if not self.ok:
            return None
        t = self.start()
        time.sleep(secs)
        self.idle_w = self.joules(t[1], self.read()) / (time.perf_counter() - t[0])
        return round(self.idle_w, 2)

    def sample(self):
        rss = psutil.Process(os.getpid()).memory_info().rss
        for p in psutil.process_iter(["name", "cmdline"]):
            try:
                if "ollama" in (p.info["name"] or "") or "ollama" in " ".join(p.info["cmdline"] or [])[:200]:
                    rss += p.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        self.peak = max(self.peak, rss)
        return rss
