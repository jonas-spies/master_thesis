from visualization.drawing_visualizer import DrawingVisualizer
from model.drawing import Drawing
from model.instance import Instance
from model.edge import Edge
from model.vertex import Vertex
from model.circle import Circle

u1 = Vertex(Circle.U, 0)
u2 = Vertex(Circle.U, 1)
u3 = Vertex(Circle.U, 2)
u4 = Vertex(Circle.U, 3)

v1 = Vertex(Circle.V, 0)
v2 = Vertex(Circle.V, 1)
v3 = Vertex(Circle.V, 2)
v4 = Vertex(Circle.V, 3)

w1 = Vertex(Circle.W, 0)
w2 = Vertex(Circle.W, 1)
w3 = Vertex(Circle.W, 2)
w4 = Vertex(Circle.W, 3)

e1 = Edge(u1,v1)
e2 = Edge(u2,v2)
e3 = Edge(u3, w1)
e4 = Edge(u4, w2)
e5 = Edge(v3, w3)
e6 = Edge(v4, w4)
instance = Instance(vertices = {
            Circle.U: [
                u1,
                u2,
                u3,
                u4
            ],
            Circle.V: [
                v1,
                v2,
                v3,
                v4
            ],
            Circle.W: [
                w1,
                w2,
                w3,
                w4
            ]
        },
        edges = [
            e1,
            e2,
            e3,
            e4,
            e5,
            e6
        ]) 
drawing = Drawing(instance, shifts= {
    e1: [0,0],
    e2: [0,0],
    e3: [0,0],
    e4: [0,0],
    e5: [0,0],
    e6: [0,0]
})
#visualizer = DrawingVisualizer(Drawing.random_from_instance(Instance.random_instance(4),-2,2))
visualizer = DrawingVisualizer(drawing)
print(drawing.crossing_number())
#visualizer.drawing.change_shift(e1, 1,1)
#visualizer.update()
visualizer.show()