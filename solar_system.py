"""Interactive 2D Solar System simulation built with Python's built-in tkinter."""

from __future__ import annotations

import math
import random
import sys
import tkinter as tk
from dataclasses import dataclass


@dataclass(frozen=True)
class PlanetSpec:
    """Configuration and astronomical facts for a solar system planet."""

    name: str
    orbit_radius: float
    radius: float
    angular_speed: float
    color: str
    initial_angle: float
    distance_au: str
    orbital_period: str
    moons: str
    fact: str
    has_rings: bool = False
    has_moon: bool = False


PLANETS: tuple[PlanetSpec, ...] = (
    PlanetSpec(
        name="Mercury",
        orbit_radius=62,
        radius=5,
        angular_speed=0.048,
        color="#b5b2a8",
        initial_angle=0.4,
        distance_au="0.39 AU",
        orbital_period="88 days",
        moons="0",
        fact="Smallest planet and closest to the Sun, with extreme temperature swings.",
    ),
    PlanetSpec(
        name="Venus",
        orbit_radius=92,
        radius=8,
        angular_speed=0.035,
        color="#e6c07b",
        initial_angle=1.8,
        distance_au="0.72 AU",
        orbital_period="225 days",
        moons="0",
        fact="Hottest planet due to a dense carbon dioxide atmosphere; rotates backward.",
    ),
    PlanetSpec(
        name="Earth",
        orbit_radius=128,
        radius=9,
        angular_speed=0.029,
        color="#4da6ff",
        initial_angle=3.1,
        distance_au="1.00 AU",
        orbital_period="365.25 days",
        moons="1",
        fact="Our home world, with liquid surface water and a protective magnetic field.",
        has_moon=True,
    ),
    PlanetSpec(
        name="Mars",
        orbit_radius=166,
        radius=7,
        angular_speed=0.023,
        color="#d96b43",
        initial_angle=5.0,
        distance_au="1.52 AU",
        orbital_period="687 days",
        moons="2",
        fact="Known as the Red Planet because of iron oxide dust on its surface.",
    ),
    PlanetSpec(
        name="Jupiter",
        orbit_radius=220,
        radius=18,
        angular_speed=0.013,
        color="#d8a878",
        initial_angle=0.9,
        distance_au="5.20 AU",
        orbital_period="11.86 years",
        moons="95",
        fact="Largest planet in the solar system, famous for its Great Red Spot storm.",
    ),
    PlanetSpec(
        name="Saturn",
        orbit_radius=278,
        radius=15,
        angular_speed=0.0095,
        color="#e3ca8f",
        initial_angle=2.6,
        distance_au="9.58 AU",
        orbital_period="29.45 years",
        moons="146",
        fact="Adorned with a bright, complex ring system made mostly of ice and rock.",
        has_rings=True,
    ),
    PlanetSpec(
        name="Uranus",
        orbit_radius=332,
        radius=12,
        angular_speed=0.0068,
        color="#7de3f4",
        initial_angle=4.1,
        distance_au="19.22 AU",
        orbital_period="84 years",
        moons="28",
        fact="An ice giant that rotates almost completely on its side.",
    ),
    PlanetSpec(
        name="Neptune",
        orbit_radius=382,
        radius=11,
        angular_speed=0.0054,
        color="#4c78ff",
        initial_angle=5.7,
        distance_au="30.05 AU",
        orbital_period="164.8 years",
        moons="16",
        fact="Farthest major planet, swept by supersonic winds.",
    ),
)


def compute_position(
    center_x: float,
    center_y: float,
    orbit_radius: float,
    angle: float,
) -> tuple[float, float]:
    """Return (x, y) coordinates on a circular orbit."""
    return (
        center_x + orbit_radius * math.cos(angle),
        center_y + orbit_radius * math.sin(angle),
    )


class SolarSystemApp:
    """Tkinter GUI application rendering an animated 2D solar system."""

    WIDTH = 1000
    HEIGHT = 840
    TICK_MS = 20

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Python Solar System Simulation")
        self.root.configure(bg="#050814")
        self.root.resizable(False, False)

        self.paused = False
        self.speed_multiplier = 1.0
        self.show_orbits = tk.BooleanVar(value=True)
        self.show_labels = tk.BooleanVar(value=True)
        self.selected_planet: PlanetSpec | None = None

        self.angles: dict[str, float] = {
            p.name: p.initial_angle for p in PLANETS
        }
        self.moon_angle = 0.0
        self.planet_positions: dict[str, tuple[float, float]] = {}

        self._build_ui()
        self._generate_stars()
        self._draw_scene()
        self._animate()

    def _build_ui(self) -> None:
        self.canvas = tk.Canvas(
            self.root,
            width=self.WIDTH,
            height=self.HEIGHT - 105,
            bg="#050814",
            highlightthickness=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self._on_canvas_click)

        controls = tk.Frame(self.root, bg="#0c1226", pady=8, padx=12)
        controls.pack(fill=tk.X)

        self.play_btn = tk.Button(
            controls,
            text="Pause",
            width=8,
            command=self._toggle_pause,
            bg="#1f2d56",
            fg="#ffffff",
            relief=tk.FLAT,
            padx=8,
            pady=4,
        )
        self.play_btn.pack(side=tk.LEFT, padx=(0, 10))

        tk.Label(
            controls, text="Speed:", bg="#0c1226", fg="#cbd5e1"
        ).pack(side=tk.LEFT)

        self.speed_scale = tk.Scale(
            controls,
            from_=0.2,
            to=4.0,
            resolution=0.2,
            orient=tk.HORIZONTAL,
            length=150,
            bg="#0c1226",
            fg="#e2e8f0",
            troughcolor="#1e293b",
            highlightthickness=0,
            command=self._on_speed_change,
        )
        self.speed_scale.set(1.0)
        self.speed_scale.pack(side=tk.LEFT, padx=(4, 14))

        tk.Checkbutton(
            controls,
            text="Orbits",
            variable=self.show_orbits,
            command=self._draw_scene,
            bg="#0c1226",
            fg="#e2e8f0",
            selectcolor="#1e293b",
            activebackground="#0c1226",
            activeforeground="#ffffff",
        ).pack(side=tk.LEFT, padx=6)

        tk.Checkbutton(
            controls,
            text="Labels",
            variable=self.show_labels,
            command=self._draw_scene,
            bg="#0c1226",
            fg="#e2e8f0",
            selectcolor="#1e293b",
            activebackground="#0c1226",
            activeforeground="#ffffff",
        ).pack(side=tk.LEFT, padx=6)

        self.info_label = tk.Label(
            self.root,
            text="Click any planet to inspect its facts. Press Space to pause/resume.",
            bg="#090e1f",
            fg="#93c5fd",
            font=("Segoe UI", 10),
            pady=8,
            padx=12,
            anchor="w",
        )
        self.info_label.pack(fill=tk.X)

        self.root.bind("<space>", lambda _event: self._toggle_pause())

    def _generate_stars(self) -> None:
        rng = random.Random(42)
        canvas_h = self.HEIGHT - 105
        self.stars = [
            (
                rng.randint(0, self.WIDTH),
                rng.randint(0, canvas_h),
                rng.choice([1, 1, 1, 2]),
                rng.choice(["#ffffff", "#cbd5e1", "#fde68a", "#bfdbfe"]),
            )
            for _ in range(140)
        ]

    def _toggle_pause(self) -> None:
        self.paused = not self.paused
        self.play_btn.config(text="Play" if self.paused else "Pause")

    def _on_speed_change(self, value: str) -> None:
        self.speed_multiplier = float(value)

    def _on_canvas_click(self, event: tk.Event) -> None:
        for planet in PLANETS:
            px, py = self.planet_positions.get(planet.name, (0.0, 0.0))
            hit_radius = max(planet.radius + 8, 16)
            if math.hypot(event.x - px, event.y - py) <= hit_radius:
                self.selected_planet = planet
                self.info_label.config(
                    text=(
                        f"{planet.name}  |  Distance: {planet.distance_au}  |  "
                        f"Orbit: {planet.orbital_period}  |  Moons: {planet.moons}  |  "
                        f"{planet.fact}"
                    )
                )
                self._draw_scene()
                return

    def _draw_scene(self) -> None:
        self.canvas.delete("all")
        cx = self.WIDTH / 2
        cy = (self.HEIGHT - 105) / 2

        for sx, sy, size, color in self.stars:
            self.canvas.create_oval(
                sx, sy, sx + size, sy + size, fill=color, outline=""
            )

        # Sun glow and core
        for glow_r, glow_color in ((38, "#3b2305"), (31, "#6b3e08"), (26, "#b45309")):
            self.canvas.create_oval(
                cx - glow_r,
                cy - glow_r,
                cx + glow_r,
                cy + glow_r,
                fill=glow_color,
                outline="",
            )
        self.canvas.create_oval(
            cx - 21, cy - 21, cx + 21, cy + 21, fill="#fbbf24", outline="#fde68a"
        )
        if self.show_labels.get():
            self.canvas.create_text(
                cx, cy + 32, text="Sun", fill="#fde68a", font=("Segoe UI", 9, "bold")
            )

        for planet in PLANETS:
            if self.show_orbits.get():
                r = planet.orbit_radius
                self.canvas.create_oval(
                    cx - r,
                    cy - r,
                    cx + r,
                    cy + r,
                    outline="#1e293b",
                    dash=(3, 4),
                )

            px, py = compute_position(
                cx, cy, planet.orbit_radius, self.angles[planet.name]
            )
            self.planet_positions[planet.name] = (px, py)

            if planet.has_rings:
                self.canvas.create_oval(
                    px - planet.radius * 1.9,
                    py - planet.radius * 0.65,
                    px + planet.radius * 1.9,
                    py + planet.radius * 0.65,
                    outline="#d6c28f",
                    width=2,
                )

            outline_color = (
                "#ffffff" if self.selected_planet == planet else planet.color
            )
            outline_width = 2 if self.selected_planet == planet else 1
            self.canvas.create_oval(
                px - planet.radius,
                py - planet.radius,
                px + planet.radius,
                py + planet.radius,
                fill=planet.color,
                outline=outline_color,
                width=outline_width,
            )

            if planet.has_moon:
                mx, my = compute_position(px, py, 17, self.moon_angle)
                self.canvas.create_oval(
                    mx - 2.5, my - 2.5, mx + 2.5, my + 2.5, fill="#e2e8f0", outline=""
                )

            if self.show_labels.get():
                self.canvas.create_text(
                    px,
                    py - planet.radius - 10,
                    text=planet.name,
                    fill="#e2e8f0",
                    font=("Segoe UI", 8),
                )

    def _animate(self) -> None:
        if not self.paused:
            for planet in PLANETS:
                self.angles[planet.name] = (
                    self.angles[planet.name]
                    + planet.angular_speed * self.speed_multiplier
                ) % (2 * math.pi)
            self.moon_angle = (
                self.moon_angle + 0.14 * self.speed_multiplier
            ) % (2 * math.pi)
            self._draw_scene()
        self.root.after(self.TICK_MS, self._animate)


def main() -> None:
    """Entry point for the solar system GUI."""
    if "--check" in sys.argv:
        # Lightweight verification mode without opening a blocking window.
        x, y = compute_position(500, 360, 100, 0.0)
        assert math.isclose(x, 600.0) and math.isclose(y, 360.0)
        assert len(PLANETS) == 8
        print("Solar system configuration and orbital math verified (8 planets).")
        return

    root = tk.Tk()
    SolarSystemApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
