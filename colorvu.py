"""Rustaq ColorVu - full-color night CCTV planner.
Camera registry, night-mode settings, storage estimate, alert rules.
Author: Alhussein Eldaw, Rawabi Systems, Muscat, Oman.
"""
from dataclasses import dataclass, field

@dataclass
class ColorVuCamera:
    name: str
    location: str
    resolution_mp: float = 4.0
    lens_mm: float = 2.8
    bitrate_mbps: float = 4.0
    supplemental_light: str = "auto"  # auto / on / off / schedule
    light_level: int = 60             # 0-100, tuned per camera
    human_vehicle_alerts: bool = True

@dataclass
class ColorVuSite:
    name: str = "Rustaq ColorVu"
    cameras: list = field(default_factory=list)

    def add(self, camera):
        self.cameras.append(camera)
        return camera

    def storage_tb(self, days=30):
        total_mbps = sum(c.bitrate_mbps for c in self.cameras)
        return round(total_mbps * 1e6 / 8 * 86400 * days / 1e12, 2)

    def night_profile(self):
        """Recommended night settings for full-color imaging."""
        return {"day_night": "Color (24/7)", "wdr": "on",
                "supplemental_light": "auto, level tuned per camera",
                "noise_reduction": "medium", "smart_alerts": "human + vehicle"}

    def summary(self):
        print(f"{self.name}: {len(self.cameras)} ColorVu cameras")
        for c in self.cameras:
            print(f"  {c.name:16} {c.location:18} {c.resolution_mp}MP  "
                  f"light={c.supplemental_light}/{c.light_level}")
        print("Night profile:", self.night_profile())
        print(f"Storage for 30 days: {self.storage_tb(30)} TB")

if __name__ == "__main__":
    site = ColorVuSite()
    site.add(ColorVuCamera("CAM-01", "Main Gate", light_level=70))
    site.add(ColorVuCamera("CAM-02", "Parking", light_level=60))
    site.add(ColorVuCamera("CAM-03", "Perimeter", light_level=80))
    site.add(ColorVuCamera("CAM-04", "Entrance", light_level=50))
    site.summary()
