import psutil

from src.domain.system.resources import SystemResources


def read_system_resources() -> SystemResources:
    mem = psutil.virtual_memory()
    freq = psutil.cpu_freq()
    return SystemResources(
        total_ram_mb=mem.total // (1024 * 1024),
        available_ram_mb=mem.available // (1024 * 1024),
        cpu_count=psutil.cpu_count(logical=False) or psutil.cpu_count() or 1,
        cpu_freq_mhz=round(freq.current, 0) if freq else None,
    )
