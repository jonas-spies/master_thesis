from dataclasses import dataclass
from .circle import Circle

@dataclass(frozen=True)
class Vertex:
    circle: Circle
    position: int