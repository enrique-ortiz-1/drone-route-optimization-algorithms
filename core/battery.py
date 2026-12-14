from dataclasses import dataclass, field


EPSILON = 1e-9


@dataclass
class Battery:
    """Represent the battery state of a delivery drone."""

    capacity: float
    remaining: float = field(init=False)
    recharge_count: int = field(default=0, init=False)

    def __post_init__(self):
        if self.capacity <= 0:
            raise ValueError("Battery capacity must be positive.")

        self.remaining = self.capacity

    def can_travel(self, energy):
        """Check whether the battery can support a flight segment."""

        return 0 <= energy <= self.remaining + EPSILON

    def consume(self, energy):
        """Consume energy during a flight segment."""

        if energy < 0:
            raise ValueError("Energy consumption cannot be negative.")

        if not self.can_travel(energy):
            return False

        self.remaining = max(0.0, self.remaining - energy)

        return True

    def recharge(self):
        """Fully recharge the battery."""

        if self.remaining < self.capacity - EPSILON:
            self.remaining = self.capacity
            self.recharge_count += 1

    @property
    def percentage(self):
        """Return the remaining battery percentage."""

        return 100 * self.remaining / self.capacity