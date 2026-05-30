from dataclasses import dataclass


@dataclass(frozen=True)
class SystemResources:
    total_ram_mb: int
    available_ram_mb: int
    cpu_count: int
    cpu_freq_mhz: float | None

    @property
    def used_ram_mb(self) -> int:
        return self.total_ram_mb - self.available_ram_mb

    @property
    def ram_usage_pct(self) -> float:
        return round(self.used_ram_mb / self.total_ram_mb * 100, 1)
