from dataclasses import dataclass
import random
from .instance import Instance
from .edge import Edge
from .circle import Circle
from itertools import combinations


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

    
    @staticmethod    
    def get_shift_index_from_tube(target: Circle, other: Circle) -> int:
        """ Returns the correct index of the shift for a vertex lying on the target circle, if the other end of the edge lies on the other circle. Edges within one circle return -1"""
        indices = {
            (Circle.U, Circle.V): 0,
            (Circle.U, Circle.W): 1,
            (Circle.V, Circle.W): 0,
            (Circle.V, Circle.U): 1,
            (Circle.W, Circle.U): 0,
            (Circle.W, Circle.V): 1,
        }
        return indices.get((target, other), -1)


    def vertex_on_circle(self, edge: Edge, circle: Circle):
        """ Returns the vertex and shift of an edge in the given circle. In the paper it is described as e_U and delta_U(e) for edge e and circle U."""
        circle1 = edge.v1.circle
        circle2 = edge.v2.circle
        shifts = self.shifts[edge]
        if (circle1 == circle):
            index = self.get_shift_index_from_tube(circle1, circle2)
            if index != -1:
                return (edge.v1, shifts[index])
        elif (circle2 == circle):
            index = self.get_shift_index_from_tube(circle2, circle1)
            if (index != -1):
                return (edge.v2, shifts[index])
        return (None, None)

            
    def signed_local_crossings_under_preferred_order(self, e,f, circle):
        """computes what is described in the paper as d_V(e,f) for a circle V and edges e,f"""
        v_e, shift_e = self.vertex_on_circle(e,circle)
        v_f, shift_f = self.vertex_on_circle(f,circle)
        if (v_e == None or v_f == None or shift_e == None or shift_f == None):
            return None
        print("New Pair")
        print(v_f.position, v_e.position)
        res = shift_f - shift_e + int(v_f.position < v_e.position)
        print(res)
        return res

    def port_before(self, e, f, port_order):
        e1 = e.v1
        e2 = e.v2
        f1 = f.v1
        f2 = f.v2
        for i, (v, shift1, shift2, neighbor) in enumerate(port_order):
            if v == e1 or v == e2:
                return 1
            elif v == f1 or v == f2:
                return 0
        return 0

    def concat_port_order(self, circle):
        destinations = {
                    Circle.U: (Circle.V, Circle.W),
                    Circle.V: (Circle.W, Circle.U),
                    Circle.W: (Circle.U, Circle.V)
                }
        first, second = destinations[circle]
        first_order = self.get_port_order(circle, first)
        second_order = self.get_port_order(circle, second)
        return first_order + second_order

    def local_crossings(self, e, f, circle):
        d = self.signed_local_crossings_under_preferred_order(e,f,circle)
        if (d is None):
            return 0
        
        order = self.concat_port_order(circle)
        
        x = int(self.port_before(f, e, order))

        return abs(d - x)

    def crossings(self, e, f):
        def common_cirlces(e,f):
            e1 = e.v1.circle
            e2 = e.v2.circle
            f1 = f.v1.circle
            f2 = f.v2.circle
            common = []
            if (e1 == f1 or e1 == f2):
                common.append(e1)
            if (e1 != e2 and (e2 == f1 or e2 == f2) ):
                common.append(e2)
            return common
        common = common_cirlces(e,f)
        res = 0
        if len(common) == 1:
            circle = common[0]
            d = self.signed_local_crossings_under_preferred_order(e, f, circle)
            if (d is not None):
                res = abs(d - 1)

        elif len(common) == 2:
            index = self.get_shift_index_from_tube(common[0], common[1])
            order = self.concat_port_order(common[index])
            y = int(self.port_before(f, e, order))
            z = int(self.port_before(e, f, order))
            first = self.signed_local_crossings_under_preferred_order(e, f, common[index])
            second = self.signed_local_crossings_under_preferred_order(e, f, common[1-index])
            if (first is None or second is None):
                res = 0
            else:
                res = abs(first - y)+ abs(second - z)
        return res

    def crossing_number(self):
        return sum(
            self.crossings(e, f)
            for e, f in combinations(self.instance.edges, 2)
        )

    def pairwise_crossing_number(self):
        return sum(
            self.crossings(e, f) > 0
            for e, f in combinations(self.instance.edges, 2)
        )