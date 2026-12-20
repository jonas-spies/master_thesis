from dataclasses import dataclass
from .vertex import Vertex

@dataclass(frozen = True)
class Edge:
    v1 : Vertex
    v2 : Vertex