import plotly.graph_objects as go
import math
from dash import Dash, dcc, html, Input, Output, State, ALL
import copy

from model.drawing import Drawing
from model.circle import Circle
#from model.vertex import Vertex
#from model.edge import Edge
#from model.instance import Instance

class DrawingVisualizer:

    def __init__(self, drawing: Drawing = Drawing.dummy_instance()):
        self.centers = {
            "U" : (0.0, 6.93),
            "V" : (-4.0, 0.0),
            "W" : (4.0, 0.0)
        }
        self.inner_radius = 0.5
        self.outer_radius = 1.5
        self.tube_width = 1.2
        self.center_x = sum(p[0] for p in self.centers.values()) / 3
        self.center_y = sum(p[1] for p in self.centers.values()) / 3
        self.port_arc_width = math.pi / 6
        self.drawing = drawing
        self.vertex_info = self.get_vertex_info()
        self.port_info = dict()
        self.snapshots = []
        self.current_snapshot = 0 #Part of Dash implementation
        self.update()

    def add_tube(self, fig, circle1, circle2):
        """Draw a simple 2D tube connecting two outer circles."""
        x1, y1 = self.centers[circle1]
        x2, y2 = self.centers[circle2]

        dx = x2 - x1
        dy = y2 - y1
        length = math.sqrt(dx**2 + dy**2)

        # Unit vector perpendicular to the tube
        px = -dy / length
        py = dx / length

        # Points at the ends of the tube
        ux = dx / length
        uy = dy / length

        start = (
            x1 + ux * self.outer_radius,
            y1 + uy * self.outer_radius
        )
        end = (
            x2 - ux * self.outer_radius,
            y2 - uy * self.outer_radius
        )

        half_width = self.tube_width / 2

        xs = [
            start[0] + px * half_width,
            end[0] + px * half_width,
            end[0] - px * half_width,
            start[0] - px * half_width,
            start[0] + px * half_width,
        ]

        ys = [
            start[1] + py * half_width,
            end[1] + py * half_width,
            end[1] - py * half_width,
            start[1] - py * half_width,
            start[1] + py * half_width,
        ]

        fig.add_trace(go.Scatter(
            x=xs,
            y=ys,
            fill="toself",
            fillcolor="lightblue",
            line=dict(color="black"),
            mode="lines",
            showlegend=False,
            name = ""
        ))

    def add_circle(self, fig, name):
        """Draw the inner and outer circles."""

        x, y = self.centers[name]

        for radius in (self.outer_radius, self.inner_radius):
            fig.add_shape(
                type="circle",
                x0=x - radius,
                y0=y - radius,
                x1=x + radius,
                y1=y + radius,
                line=dict(color="black", width=2),
                fillcolor="white",
                layer = "below"
            )

        fig.add_annotation(
            x=x,
            y=y,
            text=name,
            showarrow=False
        )

    def add_center_rays(self,fig):
        """ Draw rays from each circle center towards the middle """

         # Draw a ray from each circle center to the middle
        for name, (x, y) in self.centers.items():
            # Direction towards the common middle point
            dx = self.center_x - x
            dy = self.center_y - y
            length = math.sqrt(dx**2 + dy**2)

            # Normalize the direction
            ux = dx / length
            uy = dy / length

            # Start at the inner circle boundary
            start_x = x + ux * self.inner_radius
            start_y = y + uy * self.inner_radius
            fig.add_trace(go.Scatter(
                x=[start_x, self.center_x],
                y=[start_y, self.center_y],
                mode="lines",
                line=dict(
                    color="grey",
                    width=2,
                    dash="dash"
                ),
                name="",
                hoverinfo="skip"
            ))
        # Highlight the common meeting point
        fig.add_trace(go.Scatter(
            x=[self.center_x],
            y=[self.center_y],
            mode="markers",
            marker=dict(
                color="grey",
                size=10
            ),
            name="o",
            hoverinfo="skip"
        ))

    def get_vertex_info(self):
        vertex_info = dict()
        for circle_name in self.centers.keys():
            vertices = self.drawing.instance.vertices[Circle[circle_name]]
            n = len(vertices)

            x,y = self.centers[circle_name]
            ray_angle = math.atan2(self.center_y - y, self.center_x - x)
            offset = math.pi / n

            for vertex in vertices:
                angle = ray_angle - offset - 2 * math.pi * vertex.position / n
                vertex_x = x + self.inner_radius * math.cos(angle)
                vertex_y = y + self.inner_radius * math.sin(angle)
                vertex_info[vertex] = [angle,vertex_x, vertex_y]
        return vertex_info

    def add_vertices(self, fig):
        for vertex in self.vertex_info.keys():
            [angle, vertex_x, vertex_y] = self.vertex_info[vertex]
            fig.add_trace(go.Scatter(
                x = [vertex_x],
                y = [vertex_y],
                mode = "markers+text",
                marker = dict(color = "blue", size = 8),
                text=[f"{vertex.position}"],
                textposition="top center",
                hoverinfo="skip"
            ))

    def get_port_info(self, circle, destination):
        """ Translates the set of edges into a set of vertices, shifts, port locations and port angles relative to their respective circles and stores them as a variable of the object """
        ordered_vertices = self.drawing.get_port_order(Circle[circle], Circle[destination])
        n = len(ordered_vertices)
        if n == 0:
            return

        # Direction from circle towards the destination and vice versa
        x1, y1 = self.centers[circle]
        dx1 = self.centers[destination][0] - x1
        dy1 = self.centers[destination][1] - y1
        tube_angle1 = math.atan2(dy1, dx1)

        x2,y2 = self.centers[destination]
        dx2 = self.centers[circle][0]-x2
        dy2 = self.centers[circle][1]-y2
        tube_angle2 = math.atan2(dy2, dx2)

        # Distribute ports along an arc around the tube direction
        for i, vertex_shift__shift_neighbor in enumerate(ordered_vertices):
            if n == 1:
                angle1 = tube_angle1
                angle2 = tube_angle2
            else:
                angle1 = (
                    tube_angle1 + self.port_arc_width / 2
                    - i * self.port_arc_width / (n - 1)
                )
                angle2 = (
                    tube_angle2 - self.port_arc_width / 2
                    + i * self.port_arc_width / (n - 1)
                )
            port_x1 = x1 + self.outer_radius * math.cos(angle1)
            port_y1 = y1 + self.outer_radius * math.sin(angle1)
            port_x2 = x2 + self.outer_radius * math.cos(angle2)
            port_y2 = y2 + self.outer_radius * math.sin(angle2)
            self.port_info[(i, circle, destination)] = [(angle1, port_x1, port_y1, vertex_shift__shift_neighbor[0], vertex_shift__shift_neighbor[1]),(angle2, port_x2, port_y2, vertex_shift__shift_neighbor[3], vertex_shift__shift_neighbor[2])]
   
    def add_ports(self, fig):
        def add_port(x1,y1, x2, y2):
            fig.add_trace(go.Scatter(
                x=[x1, x2],
                y=[y1, y2],
                mode = "lines",
                line=dict(color="black", width = 2),
                showlegend=False,
                hoverinfo="skip"
            ))
            fig.add_trace(go.Scatter(
                x=[x1],
                y=[y1],
                mode="markers+text",
                marker=dict(color="red", size=8),
                showlegend=False,
                hoverinfo="skip"
            )) 

            fig.add_trace(go.Scatter(
                x=[x2],
                y=[y2],
                mode="markers+text",
                marker=dict(color="red", size=8),
                showlegend=False,
                hoverinfo="skip"
            ))
        def add_spiral(circle, vx, vy, vangle, shift, portx, porty, pangle):
            # Center of the circle
            x, y = self.centers[circle.value]

            # Angle of the ray pointing towards the common center
            ray_angle = math.atan2(
                self.center_y - y,
                self.center_x - x
            )

            # Radii of the starting and ending points
            r0 = self.inner_radius
            r1 = self.outer_radius

            # Determine the correct angular displacement
            start_sector = math.floor(
                (vangle - ray_angle) / (2 * math.pi)
            )

            end_sector = math.floor(
                (pangle - ray_angle) / (2 * math.pi)
            )

            if shift >= 0:
                # Clockwise: cross the ray shift times
                target_sector = start_sector - shift
            else:
                # Counterclockwise: cross the ray abs(shift) times
                target_sector = start_sector - shift

            rotations = target_sector - end_sector

            total_angle = pangle + rotations * 2 * math.pi - vangle

            # Generate spiral coordinates
            steps = 500
            t_values = [i / (steps - 1) for i in range(steps)]

            spiral_x = [x + (r0 + (r1 - r0) * t) * math.cos(vangle + total_angle * t) for t in t_values]
            spiral_y = [y + (r0 + (r1 - r0) * t) * math.sin(vangle + total_angle * t) for t in t_values]

            # Draw spiral
            fig.add_trace(go.Scatter(
                x=spiral_x,
                y=spiral_y,
                mode="lines",
                line=dict(color="black", width=1.5),
                showlegend=False,
                hoverinfo="skip"
            ))

        for (i, circle, destination) in self.port_info.keys():
            (pangle1, port_x1, port_y1, v1, shift1),(pangle2, port_x2, port_y2, v2, shift2) = self.port_info[(i, circle, destination)]
            (vangle1, vx1, vy1) = self.vertex_info[v1]
            (vangle2, vx2, vy2) = self.vertex_info[v2]
            add_spiral(v1.circle, vx1, vy1, vangle1, shift1, port_x1, port_y1, pangle1)
            add_spiral(v2.circle, vx2, vy2, vangle2, shift2, port_x2, port_y2, pangle2)
            add_port(port_x1, port_y1, port_x2, port_y2)

    def update(self):
        fig = go.Figure()
        self.get_port_info("U", "V")
        self.get_port_info("V", "W")
        self.get_port_info("W", "U")

        # First draw the three tubes
        self.add_tube(fig, "U", "V")
        self.add_tube(fig, "V", "W")
        self.add_tube(fig, "W", "U")

        # Then draw the circles over the tube ends
        for name in ("U", "V", "W"):
            self.add_circle(fig, name)

        self.add_center_rays(fig)

        self.add_ports(fig)
        self.add_vertices(fig)
        
        fig.update_layout(
            width=850,
            height=750,
            showlegend=False,
            xaxis=dict(
                visible=False,
                scaleanchor="y",
                scaleratio=1
            ),
            yaxis=dict(
                visible=False
            )
        )
        self.snapshots.append({"figure": fig, 
                              "shifts": copy.deepcopy(self.drawing.shifts)
                              })
        self.current_snapshot = len(self.snapshots) - 1

    def show(self):
        app = Dash(__name__)
        edges = self.drawing.instance.edges
        length = len(edges)
        edge_inputs = [
            html.Div([
                html.Label(f"Edge {i}: {edge}"),

                dcc.Input(
                    id={"type": "shift-input", "index": 2*i},
                    type="number",
                    value=int(self.drawing.shifts[edge][0]),
                    step=1,
                    style={"width": "65px"}
                ),

                dcc.Input(
                    id={"type": "shift-input", "index": 2*i+1},
                    type="number",
                    value=int(self.drawing.shifts[edge][1]),
                    step=1,
                    style={"width": "65px"}
                )
            ], style={"marginBottom": "12px"})
            for i, edge in enumerate(edges)   
        ]

        app.layout = html.Div([
            html.Div([
                dcc.Graph(
                    id="drawing",
                    figure=self.snapshots[-1]["figure"]
                ),

                html.Button("Previous", id="previous"),
                html.Button("Next", id="next"),

                html.Div(id="snapshot-label")
            ], style={
                "width": "75%",
                "display": "inline-block",
                "verticalAlign": "top"
            }),

            html.Div([
                html.H3("Edge shifts"),
                *edge_inputs,
                html.Button("Update", id="update")
            ], style={
                "width": "23%",
                "display": "inline-block",
                "verticalAlign": "top"
            })
        ])

        @app.callback(
            Output("drawing", "figure"),
            Output("snapshot-label", "children"),
            Input("previous", "n_clicks"),
            Input("next", "n_clicks"),
            Input("update", "n_clicks"),
            State({"type": "shift-input", "index": ALL}, "value"),
            prevent_initial_call=True
        )
        def navigate(previous, next_, update, shifts):
            from dash import ctx

            if ctx.triggered_id == "update":
                for i,edge in enumerate(edges):
                    self.drawing.change_shift(edge, shifts[2*i], shifts[2*i+1])
                self.update()

            elif ctx.triggered_id == "previous":
                self.current_snapshot = max(
                    0, self.current_snapshot - 1
                )

            elif ctx.triggered_id == "next":
                self.current_snapshot = min(
                    len(self.snapshots) - 1,
                    self.current_snapshot + 1
                )

            fig = self.snapshots[self.current_snapshot]["figure"]

            return (
                fig,
                f"Snapshot {self.current_snapshot + 1} "
                f"/ {len(self.snapshots)}"
            )

        app.run(debug=True)


        """if not self.snapshots:
            return
        fig = go.Figure(data = self.snapshots[0].data,
                        layout = self.snapshots[0].layout)
        frames = []

        for i, snapshot in enumerate(self.snapshots):
            frames.append(
                go.Frame(data = snapshot.data,
                         name = str(i),
                         layout = snapshot.layout)
            )

        fig.frames = frames
        fig.update_layout(
            updatemenus=[
                dict(
                    type="buttons",
                    buttons=[
                        dict(
                            label="Previous",
                            method="animate",
                            args=[
                                [str(i - 1)],
                                {"mode": "immediate",
                                "frame": {"duration": 0, "redraw": True},
                                "transition": {"duration": 0}
                                }
                            ]
                        ),
                        dict(
                            label="Next",
                            method="animate",
                            args=[
                                [str(i + 1)],
                                {"mode": "immediate",
                                "frame": {"duration": 0, "redraw": True},
                                "transition": {"duration": 0}
                                }
                            ]
                        )
                    ]
                )
            ],
            sliders=[
                dict(
                    steps=[
                        dict(
                            method="animate",
                            args=[
                                [str(i)],
                                {"mode": "immediate",
                                "frame": {"duration": 0, "redraw": True},
                                "transition": {"duration": 0}
                                }
                            ],
                            label=f"Step {i}"
                        )
                        for i in range(len(self.snapshots))
                    ]
                )
            ]
        )

        fig.show()"""
