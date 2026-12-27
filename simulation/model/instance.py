from dataclasses import dataclass
import random
from .vertex import Vertex
from .edge import Edge
from .circle import Circle

@dataclass(frozen=True)
class Instance:
    vertices: dict[Circle, list[Vertex]]
    edges: list[Edge]

    @classmethod
    def dummy_instance(cls):
        vertices = {
            Circle.U: [
                Vertex(Circle.U, 0),
                Vertex(Circle.U, 1),
                Vertex(Circle.U, 2),
                Vertex(Circle.U, 3)
            ],
            Circle.V: [
                Vertex(Circle.V, 0),
                Vertex(Circle.V, 1),
                Vertex(Circle.V, 2),
                Vertex(Circle.V, 3)
            ],
            Circle.W: [
                Vertex(Circle.W, 0),
                Vertex(Circle.W, 1),
                Vertex(Circle.W, 2),
                Vertex(Circle.W, 3)
            ]
        }
        edges = [
            Edge(vertices[Circle.U][0], vertices[Circle.V][0]),
            Edge(vertices[Circle.U][1], vertices[Circle.V][1]),
            Edge(vertices[Circle.U][2], vertices[Circle.W][0]),
            Edge(vertices[Circle.U][3], vertices[Circle.W][1]),
            Edge(vertices[Circle.V][2], vertices[Circle.W][2]),
            Edge(vertices[Circle.V][3], vertices[Circle.W][3])
        ]
        return cls(vertices, edges)

    @classmethod
    def random_instance(cls, n, seed = None):
        """
        Produces as maximal matching randomly by shuffling the list of all vertices, then matching each vertex with the first available vertex from a different circle.
        """
        rng = random.Random(seed)

        vertices = {
            circle: [
                Vertex(circle, i) for i in range(n)
            ]
            for circle in Circle
        }

        available_vertices: list[Vertex | None] = [
            vertex
            for circle_vertices in vertices.values()
            for vertex in circle_vertices
        ]
        rng.shuffle(available_vertices)

        edges = []

        for i in range(len(available_vertices) - 1):
            v1 = available_vertices[i]
            if v1 is None:
                continue
            circle = v1.circle
            for j in range(i+1, len(available_vertices)):
                v2 = available_vertices[j]
                if v2 is None:
                    continue
                if circle != v2.circle:
                    edges.append(Edge(v1, v2))
                    available_vertices[j] = None
                    break

        return cls(vertices, edges)