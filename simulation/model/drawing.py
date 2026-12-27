from dataclasses import dataclass
import random
from .instance import Instance
from .edge import Edge
from .circle import Circle


@dataclass
class Drawing:
    """
    The shifts are ordered (UV), (WU), (VW) 
    """
    instance: Instance
    shifts: dict[Edge, tuple[int,int]]
    port_order: dict #Use Getter method for this

    def __init__(self, instance, shifts):
        self.instance = instance
        self.shifts = shifts
        self.port_order = {(circle, destination) : None for circle in Circle for destination in Circle if circle != destination}

    def change_shift(self, edge: Edge, shift1: int, shift2: int):
        self.shifts[edge] = (shift1, shift2)
        self.port_order[edge.v1.circle, edge.v2.circle] = None
        self.port_order[edge.v2.circle, edge.v1.circle] = None

    @classmethod
    def random_from_instance(cls, instance = Instance.dummy_instance(), min=-4, max=4, seed = None):
        """ Creates a random drawing of a given instance (default is the dummy instance), with a minimum and maximum number for the shifts, default is [-4,4] """
        rng = random.Random(seed)
        shifts = {
            edge: (rng.randint(min,max), rng.randint(min,max)) 
            for edge in instance.edges
        }
        return cls(instance, shifts)
    
    @classmethod
    def from_instance(cls, instance: Instance):
        """
        Creates a default drawing from an instance where every shift is 0
        """
        shifts = {
            edge:(0,0)
            for edge in instance.edges
        }
        return cls(instance, shifts)

    def get_port_order(self, circle, destination):
        order = self.port_order[(circle, destination)]
        if (order is None):
            order = self.get_vertices_in_port_order(circle, destination)
            self.port_order[(circle, destination)] = order
        return order

    def copy(self):
        return Drawing(instance = self.instance, shifts = self.shifts.copy())

    @classmethod
    def dummy_instance(cls):
        return cls.from_instance(Instance.dummy_instance())

    def get_vertices_in_port_order(self, circle, destination):
        """ Currently assumes Matchings.
        Return vertices ordered by decreasing edge shift, ties broken by increasing position in the linear order. Switching circle and destination will not reverse the order, so make sure to get them right or the port order will be inversed. """
        vertices = []
        for edge in self.instance.edges:
            if (edge.v1.circle == circle and edge.v2.circle == destination):
                vertex = edge.v1
                shift = self.shifts[edge]
                shift1 = shift[0]
                shift2 = shift[1]
                neighbor = edge.v2
            elif (edge.v2.circle == circle and edge.v1.circle == destination):
                vertex = edge.v2
                shift = self.shifts[edge]
                shift1 = shift[0]
                shift2 = shift[1]
                neighbor = edge.v1
            else:
                continue
            vertices.append( (vertex, shift1 , shift2, neighbor) )
        vertices.sort(key=lambda item: (-item[1], item[0].position))
        return vertices